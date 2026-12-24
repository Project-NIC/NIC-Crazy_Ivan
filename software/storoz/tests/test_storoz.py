import os
import socket
import tempfile
import threading
import time
import unittest

import storoz                                      # noqa: F401, puts the protocol on the path
from storoz import State, Storoz, Watch, describe, mark
from storoz.buttons import EV_KEY, EVENT, KEY_VOICECOMMAND, Hold, find
from storoz.core import limits, too_hot
from storoz.core import RUNNING
from mamkalink import Daemon
from ci import btp, stp
from suitsim import Mamka, Suit


class FakeSystemd:
    def __init__(self, active=()):
        self.active, self.isolated, self.offs = set(active), [], 0

    def is_active(self, unit):
        return unit in self.active

    def isolate(self, unit):
        self.isolated.append(unit)
        self.active = {u for u in self.active if not u.endswith(".target")} | {unit}

    def poweroff(self):
        self.offs += 1


def bms(bit: int) -> bytes:
    return stp.frames_datagram([stp.event(stp.EV_BMS_ALARM, bit, 0)])


def zone(root: str, n: int, name: str, trips, temp: int) -> str:
    """A thermal zone as sysfs shows it: its type, its trips (type, m°C) and its temperature."""
    z = os.path.join(root, f"thermal_zone{n}")
    os.makedirs(z)
    files = {"type": name, "temp": temp}
    for i, (kind, t) in enumerate(trips):
        files[f"trip_point_{i}_type"], files[f"trip_point_{i}_temp"] = kind, t
    for k, v in files.items():
        with open(os.path.join(z, k), "w") as f:
            f.write(f"{v}\n")
    return os.path.join(z, "temp")


def headband(root: str, n: int = 3) -> int:
    """Her input device as Baťa's sysfs and /dev show it, a FIFO in its place; the writing end."""
    os.makedirs(os.path.join(root, "sys", "event1", "device"))
    with open(os.path.join(root, "sys", "event1", "device", "name"), "w") as f:
        f.write("Logitech USB Keyboard\n")
    os.makedirs(os.path.join(root, "sys", f"event{n}", "device"))
    with open(os.path.join(root, "sys", f"event{n}", "device", "name"), "w") as f:
        f.write("Project-NIC Natasa\n")
    os.makedirs(os.path.join(root, "dev"))
    os.mkfifo(os.path.join(root, "dev", f"event{n}"))
    return os.open(os.path.join(root, "dev", f"event{n}"), os.O_RDWR)


def key(code: int, value: int) -> bytes:
    """A key's event and the report's end, as the kernel gives them."""
    return EVENT.pack(0, 0, EV_KEY, code, value) + EVENT.pack(0, 0, 0, 0, 0)


def block(soc: int = 80, alarms: int = 0, pack_mv: int = 13200) -> bytes:
    """Her chip 0x04 as she answers a read of it."""
    values = stp.bms_block([3300] * 4, pack_mv, -2000, [250, 260, 240], alarms, soc, 120 * soc)
    ask = stp.read(stp.MAMKA, stp.CHIP_BMS, 0, stp.BMS_LEN)
    return stp.frames_datagram([stp.read_answer(stp.Frame.unpack(ask), values)])


def power(which: int) -> bytes:
    """Her event 5, a power command taken."""
    return stp.frames_datagram([stp.event(stp.EV_POWER, which, 0)])


def said(unit: int, driving: bool) -> bytes:
    """A unit's diagnostics, its bias driver on or off, in a cycle."""
    flags = 0xFF & ~stp.F_BIAS_OFF if driving else 0xFF
    return cycle(31, [stp.Diagnostics(unit, 31, flags=flags).pack()])


def cycle(n: int, extra=()) -> bytes:
    return stp.cycle_datagram(n, [None], [stp.DATA2_LEN], list(extra))


class TestCore(unittest.TestCase):
    def test_the_state_in_its_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "storoz", "state")
            self.assertEqual((State(path).read(), describe(path)), (None, "unknown"))
            State(path).write(6)
            self.assertEqual((State(path).read(), describe(path)),
                             (6, "halted: a protective BMS alarm"))
            State(path).write(RUNNING)
            self.assertEqual(describe(path), "running")

    def test_the_bms_alarms_and_her_silence(self):
        w = Watch(0.0, silent_s=3)
        self.assertIsNone(w.datagram(bms(6), 1.0))           # the charge's over-current: shown
        self.assertEqual(w.datagram(bms(13), 1.5), 6)        # over-current on discharge
        self.assertIsNone(w.datagram(bms(4), 1.6))           # the end of a charge: shown
        self.assertEqual(w.said[-1], "the BMS's alarm 4, a cell over its voltage")
        d = cycle(9, [stp.event(stp.EV_BMS_ALARM, 11, 9)])
        self.assertEqual(w.datagram(d, 2.0), 6)              # in a cycle's seven places too
        w = Watch(2.0, silent_s=3)
        self.assertIsNone(w.tick(4.9))
        self.assertEqual(w.tick(5.1), 4)                     # 3 s without a datagram of hers

    def test_the_alarms_on_before_he_watched(self):
        w = Watch(0.0)
        self.assertIsNone(w.datagram(block(0, pack_mv=0), 0.1))   # she has not read it yet
        self.assertFalse(w.battery)
        self.assertIsNone(w.datagram(block(alarms=1 << 4 | 1 << 17), 0.2))
        self.assertTrue(w.battery)
        self.assertEqual(len(w.said), 2)                     # both into the journal
        self.assertIsNone(w.datagram(block(alarms=1 << 4 | 1 << 17), 1.2))
        self.assertEqual(len(w.said), 2)                     # and once
        self.assertEqual(Watch(0.0).datagram(block(alarms=1 << 4 | 1 << 11), 0.1), 6)

    def test_the_battery_low_and_at_its_end(self):
        w = Watch(0.0)
        for _ in range(3):
            self.assertIsNone(w.datagram(block(0, pack_mv=0), 0.5))   # no reading yet, no 0 %
        for soc in (21, 21, 20, 20):
            self.assertIsNone(w.datagram(block(soc), 1.0))
        self.assertIsNone(w.low)
        self.assertIsNone(w.datagram(block(20), 1.0))        # low, and it halts nothing
        self.assertEqual((w.low[0], w.low[1].pack_mv), (20, 13200))
        self.assertEqual(w.said, ["the battery at 20 %"])
        w = Watch(2.0, charge=w.charge)                      # a new watch, the same battery
        for soc in (20, 20, 20, 0, 0):
            w.datagram(block(soc), 3.0)
        self.assertEqual((w.low, w.said), (None, []))        # told once
        w.datagram(block(0), 4.0)
        self.assertEqual(w.low[0], 0)
        self.assertEqual(w.said, ["the battery at 0 %, the suit shut down in 20 s"])

    def test_two_modules_driving_the_bias(self):
        w = Watch(0.0)
        a, b = 0x61, 0x62
        for _ in range(9):
            self.assertIsNone(w.datagram(said(a, True), 1.0))    # one drives: as it should be
            self.assertIsNone(w.datagram(said(b, False), 1.0))
        self.assertIsNone(w.datagram(said(b, True), 1.1))        # the bias moved: b on, and a's
        self.assertIsNone(w.datagram(said(a, False), 1.1))       # diagnostics later say it is off
        for _ in range(9):
            self.assertIsNone(w.datagram(said(b, True), 1.2))
        self.assertIsNone(w.datagram(said(a, True), 1.3))
        self.assertIsNone(w.datagram(said(a, True), 1.3))
        self.assertEqual(w.datagram(said(a, True), 1.3), 11)     # both, three times over
        self.assertIsNone(w.datagram(power(3), 1.4))             # the lines off: nobody drives
        self.assertIsNone(w.datagram(said(a, True), 1.5))

    def test_her_resets_and_her_shutdown(self):
        reset = stp.frames_datagram([stp.event(stp.EV_RESET, 5, 0)])
        w = Watch(0.0, cycles_s=1)
        w.datagram(cycle(1), 1.0)
        self.assertIsNone(w.datagram(reset, 2.0))            # she brings the lines up by herself
        w.datagram(bms(6), 3.5)
        self.assertIsNone(w.tick(3.6))                       # and no cycles are missed meanwhile
        self.assertIsNone(w.datagram(reset, 63.0))           # over a minute later
        self.assertEqual(w.datagram(reset, 70.0), 4)         # she does not hold
        self.assertFalse(w.off)
        for d in (power(1), stp.frames_datagram([stp.event(stp.EV_LOW_PACK, 0, 0)])):
            w = Watch(0.0)
            self.assertIsNone(w.datagram(d, 1.0))
            self.assertTrue(w.off)

    def test_her_cycles_silent(self):
        w = Watch(0.0, silent_s=3, cycles_s=1)
        w.datagram(bms(6), 0.5)                              # a datagram of hers, not a cycle
        self.assertIsNone(w.tick(2.0))                       # not measuring yet
        w.datagram(cycle(1), 2.0)
        w.datagram(bms(6), 3.5)
        self.assertEqual(w.tick(3.6), 3)                     # she answers, and no cycle
        w.datagram(cycle(2, [stp.event(stp.EV_POWER, 3, 2)]), 4.0)   # the power's command 3
        w.datagram(bms(6), 5.5)
        self.assertIsNone(w.tick(5.6))                       # the cycles stopped on purpose
        w.datagram(cycle(3), 6.0)                            # measuring again
        self.assertIsNone(w.tick(8.0))                       # nothing at all: wait for her silence
        self.assertEqual(w.tick(9.1), 4)
        w.datagram(cycle(4), 10.0)
        w.datagram(stp.frames_datagram([stp.event(stp.EV_STOPPED, 0, 5)]), 10.1)   # *stop*
        w.datagram(bms(6), 11.5)
        self.assertIsNone(w.tick(11.6))                      # stopped on purpose too

    def test_the_thermal_zones(self):
        with tempfile.TemporaryDirectory() as d:
            temp = zone(d, 0, "bigcore0-thermal", [("passive", 85000), ("critical", 115000)], 86000)
            npu = zone(d, 1, "npu-thermal", [("critical", 115000)], 60000)
            self.assertEqual(limits(d), {"bigcore0-thermal": (temp, 90000),
                                         "npu-thermal": (npu, 90000)})
            self.assertIsNone(too_hot(limits(d)))           # throttled from 85 °C: the kernel's
            with open(temp, "w") as f:
                f.write("90000\n")
            self.assertEqual(too_hot(limits(d)), "bigcore0-thermal")

    def test_her_main_button_held(self):
        with tempfile.TemporaryDirectory() as d:
            w = headband(d)
            sysfs, dev = os.path.join(d, "sys"), os.path.join(d, "dev")
            self.assertEqual(find(sysfs), "event3")
            self.assertIsNone(find(os.path.join(d, "none")))
            h = Hold(sysfs, dev, hold_s=3.0)
            h.open()
            os.write(w, key(KEY_VOICECOMMAND, 1) + key(0x73, 1))   # hers and volume +
            h.read(10.0)
            self.assertFalse(h.held(12.9))
            os.write(w, key(KEY_VOICECOMMAND, 2))                   # the kernel's repeat
            h.read(13.0)
            self.assertTrue(h.held(13.0))
            self.assertFalse(h.held(14.0))                          # once for a press
            os.write(w, key(KEY_VOICECOMMAND, 1))
            h.read(20.0)
            os.write(w, key(KEY_VOICECOMMAND, 0))                   # let go at 1 s
            h.read(21.0)
            self.assertFalse(h.held(30.0))
            h.close()
            os.close(w)


class TestStart(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.state = os.path.join(self.d.name, "run", "state")
        self.mark = os.path.join(self.d.name, "clean")

    def tearDown(self):
        self.d.cleanup()

    def storoz(self, systemd):
        return Storoz(systemd, self.state, self.mark, link=os.path.join(self.d.name, "none"),
                      thermal=os.path.join(self.d.name, "none"))

    def test_a_clean_start(self):
        open(self.mark, "w").close()
        sd = FakeSystemd({"storoz.target"})
        self.assertEqual(self.storoz(sd).start(), RUNNING)
        self.assertEqual((sd.isolated, os.path.exists(self.mark)), (["suit.target"], False))

    def test_an_unclean_start(self):
        sd = FakeSystemd({"storoz.target"})
        self.assertEqual(self.storoz(sd).start(), 10)
        self.assertEqual(sd.isolated, ["storoz.target"])

    def test_started_again(self):
        sd = FakeSystemd({"suit.target"})                    # while the suit runs: carries on
        self.assertEqual((self.storoz(sd).start(), sd.isolated), (RUNNING, []))
        State(self.state).write(6)
        sd = FakeSystemd({"storoz.target"})                  # while halted: the same reason
        self.assertEqual((self.storoz(sd).start(), sd.isolated), (6, []))
        State(self.state).write(RUNNING)                     # died before the suit's target came
        sd = FakeSystemd({"storoz.target"})
        self.assertEqual((self.storoz(sd).start(), sd.isolated), (RUNNING, ["suit.target"]))

    def test_the_wait_at_the_batterys_end(self):
        now = [0.0]
        s = Storoz(FakeSystemd(), self.state, self.mark, link=os.path.join(self.d.name, "none"),
                   clock=lambda: now[0])

        def commands(at, *socs):
            now[0] = at
            for soc in socs:
                s.watch.datagram(block(soc), at)
            asked = [stp.Frame.unpack(f) for f in s._battery()]
            self.assertEqual(asked[0].body, bytes([stp.CHIP_BMS, 0, stp.BMS_LEN]))
            return [f.body[2] for f in asked if f.kind == stp.K_WRITE]
        self.assertEqual(commands(0.0), [])                  # nothing known of the battery
        self.assertEqual(commands(1.0, 1, 1, 1), [])
        self.assertEqual(commands(10.0, 0, 0, 0), [])        # the wearer told, the wait begun
        self.assertEqual(commands(29.9, 0), [])
        self.assertEqual(commands(30.0, 2), [])              # not at 0 %: called off
        self.assertEqual(commands(40.0, 0, 0, 0), [])
        self.assertEqual(commands(59.9, 0), [])
        self.assertEqual(commands(60.0, 0), [stp.POWER_OFF])
        self.assertEqual(commands(61.0, 0), [stp.POWER_OFF])     # until she says it is taken
        s.going = True
        self.assertEqual(commands(62.0, 0), [])

    def test_the_mark_only_of_a_suit_that_ran(self):
        self.assertFalse(mark(self.state, self.mark))        # no state of this boot
        State(self.state).write(6)
        self.assertFalse(mark(self.state, self.mark))        # halted: the next start halted too
        self.assertFalse(os.path.exists(self.mark))
        State(self.state).write(RUNNING)
        self.assertTrue(mark(self.state, self.mark))
        self.assertTrue(os.path.exists(self.mark))


class TestThroughTheLink(unittest.TestCase):
    """Storož, the link and the simulator's Mamka behind a UDP socket, on this machine."""

    active = {"suit.target", "suit-map.service"}             # started while the suit runs

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.her = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.her.bind(("127.0.0.1", 0))
        path = os.path.join(self.d.name, "link.sock")
        self.link = Daemon(path, "127.0.0.1", 0, "127.0.0.1", self.her.getsockname()[1])
        self.bata = self.link.udp.getsockname()
        self.mamka = Mamka(Suit.standard(2, gloves=False, socks=False).units)
        self.answering = True
        self.threads = [threading.Thread(target=self.link.serve),
                        threading.Thread(target=self.serve_her)]
        self.commands = []                                   # the power's commands she got
        self.sd = FakeSystemd(self.active)
        self.state = os.path.join(self.d.name, "state")
        self.mark = os.path.join(self.d.name, "clean")
        open(self.mark, "w").close()
        thermal = os.path.join(self.d.name, "thermal")
        self.temp = zone(thermal, 0, "npu-thermal", [("critical", 115000)], 70000)
        self.port = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   # as ci-btp.socket holds it
        self.port.bind(("127.0.0.1", 0))
        self.button = headband(self.d.name)
        hold = Hold(os.path.join(self.d.name, "sys"), os.path.join(self.d.name, "dev"),
                    hold_s=0.3)
        self.s = Storoz(self.sd, self.state, self.mark, path, tick=0.05, silent_s=0.5,
                        cycles_s=0.3, link_s=0.3, off_s=0.3, thermal=thermal, port=self.port,
                        buttons=hold)
        self.threads.append(threading.Thread(target=self.s.serve))
        for t in self.threads:
            t.start()

    def serve_her(self):
        self.her.settimeout(0.2)
        while self.link_up():
            try:
                d, _ = self.her.recvfrom(2048)
            except (TimeoutError, OSError):
                continue
            for f in map(stp.Frame.unpack, stp.parse_frames(stp.parse_datagram(d)[2])):
                if f.unit == stp.MAMKA and f.kind == stp.K_WRITE and f.body[1] == stp.REG_POWER:
                    self.commands.append(f.body[2])
            if self.answering:
                for up in self.mamka.down(d):
                    self.her.sendto(up, self.bata)

    def link_up(self):
        return getattr(self, "_up", True)

    def tearDown(self):
        self.s.stop()
        self.link.stop()
        self._up = False
        for t in self.threads:
            t.join()
        self.her.close()
        self.port.close()
        os.close(self.button)
        self.d.cleanup()

    def battery(self, soc):
        """What the BMS says of its charge from now on."""
        self.mamka.bms = stp.Battery((3200,) * 4, 12800, -2000, (250, 260, 240), 0, soc,
                                     120 * soc).pack()

    def wait_for(self, what, seconds=3.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end and not what():
            time.sleep(0.02)
        return what()

    def test_a_bms_alarm_halts_and_mamka_is_told(self):
        time.sleep(0.8)                                      # she answers: not silent
        self.assertEqual(State(self.state).read(), RUNNING)
        self.her.sendto(bms(14), self.bata)                  # a short on discharge
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 6))
        self.assertIn("storoz.target", self.sd.isolated)
        self.assertTrue(self.wait_for(lambda: self.mamka.regs.get(stp.REG_POWER) == 4))
        self.assertEqual(self.mamka.regs[stp.REG_REASON], 6)
        Storoz(self.sd, self.state, link=self.s.link_path).resume()   # `storoz resume`
        self.assertTrue(self.wait_for(lambda: self.commands[-1] == 6))
        self.assertEqual(self.sd.isolated[-1], "suit.target")
        self.assertTrue(self.wait_for(lambda: self.s.reason == RUNNING))
        time.sleep(0.3)
        self.assertEqual(self.commands[-3:], [4, 5, 6])      # the suit asked for, and once

    def test_her_cycles_stopped_on_purpose_then_lost(self):
        def cycles(n):
            for i in range(n):
                self.her.sendto(cycle(i), self.bata)
                time.sleep(0.05)
        cycles(6)
        c = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        c.connect(self.s.link_path)
        c.send(stp.frames_datagram([stp.power(3)]))         # a bring-up again: her event 5 first
        time.sleep(0.8)
        self.assertEqual(self.mamka.regs.get(stp.REG_POWER), 3)
        self.assertEqual(State(self.state).read(), RUNNING)
        cycles(6)                                            # measuring again, then none
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 3))
        c.close()

    def test_over_temperature(self):
        time.sleep(0.3)
        self.assertEqual(State(self.state).read(), RUNNING)
        with open(self.temp, "w") as f:
            f.write("90500\n")
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 5))
        self.assertTrue(self.wait_for(lambda: self.mamka.regs.get(stp.REG_REASON) == 5))

    def test_the_subscribers_told(self):
        def client(types, cls):
            c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            c.bind(("127.0.0.1", 0))
            c.settimeout(2.0)
            ask = btp.subscribe(types, btp.RATE_32, cls)
            c.sendto(ask, self.port.getsockname())
            self.assertEqual(c.recv(64), ask)            # answered as Baťa answers
            return c

        def events(c, n):
            out = []
            while len(out) < n:
                f = btp.Frame.unpack(c.recv(1024))
                out.append(tuple(f.packets[0].data[:3]))
            return out

        time.sleep(0.3)                                  # Storož on the link first
        self.her.sendto(bms(14), self.bata)
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 6))
        told = client(1 << btp.P_EVENT, btp.CLASS_128)
        other = client(1 << btp.P_SNAPSHOT, btp.CLASS_256)
        first, again = events(told, 2)
        self.assertEqual(first[1:], (btp.E_HALTED, 6))
        self.assertEqual(again, first)                   # one event, repeated with its count
        f = btp.Frame.unpack(other.recv(1024))
        self.assertEqual((f.kind, f.cls), (btp.KIND_ALIVE, btp.CLASS_256))
        Storoz(self.sd, self.state, link=self.s.link_path).resume()
        while True:
            e = events(told, 1)[0]
            if e[1] == btp.E_RUNNING:
                break
        self.assertEqual(e, ((first[0] + 1) & 0xFF, btp.E_RUNNING, 0))
        told.close()
        other.close()

    def test_her_main_button_held_resumes(self):
        time.sleep(0.3)
        self.her.sendto(bms(14), self.bata)                  # 6, which a hold does not clear
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 6))
        time.sleep(0.2)
        self.assertIsNone(self.s.buttons.fd)
        Storoz(self.sd, self.state, link=self.s.link_path).resume()
        self.assertTrue(self.wait_for(lambda: self.s.reason == RUNNING))
        Storoz(self.sd, self.state, link=self.s.link_path).halt(9)    # `storoz halt`
        self.assertTrue(self.wait_for(lambda: self.s.buttons.fd is not None))
        self.assertTrue(self.wait_for(lambda: self.mamka.regs.get(stp.REG_POWER) == 4))
        os.write(self.button, key(KEY_VOICECOMMAND, 1))
        time.sleep(0.1)
        os.write(self.button, key(KEY_VOICECOMMAND, 0))     # too short
        time.sleep(0.5)
        self.assertEqual(State(self.state).read(), 9)
        os.write(self.button, key(KEY_VOICECOMMAND, 1))     # held
        self.assertTrue(self.wait_for(lambda: self.commands[-2:] == [5, 6]))
        self.assertEqual(State(self.state).read(), RUNNING)
        self.assertEqual(self.sd.isolated[-1], "suit.target")
        self.assertTrue(self.wait_for(lambda: self.s.buttons.fd is None))

    def test_two_drivers_halt_and_are_switched_off(self):
        time.sleep(0.2)
        for u in self.mamka.units:
            u.number = 0x61 + self.mamka.units.index(u)
            u.regs[(stp.CHIP_UNIT, stp.REG_BIAS)] = 1
        for _ in range(3):
            for u in self.mamka.units:
                self.her.sendto(said(u.number, True), self.bata)
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 11))
        self.assertTrue(self.wait_for(lambda: not any(
            u.regs[(stp.CHIP_UNIT, stp.REG_BIAS)] for u in self.mamka.units)))

    def test_mamka_shuts_the_suit_down(self):
        time.sleep(0.2)
        self.assertEqual(self.sd.offs, 0)
        c = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        c.connect(self.s.link_path)
        c.send(stp.frames_datagram([stp.power(stp.POWER_OFF)]))      # a long press, say
        self.assertTrue(self.wait_for(lambda: self.sd.offs == 1))
        self.her.sendto(power(1), self.bata)
        time.sleep(0.2)
        self.assertEqual((self.sd.offs, State(self.state).read()), (1, RUNNING))   # once
        c.close()

    def test_the_battery_low_then_at_its_end(self):
        self.battery(20)
        self.assertTrue(self.wait_for(lambda: self.s.low is not None))
        time.sleep(0.6)                                      # longer than the wait at 0 %
        self.assertEqual((State(self.state).read(), self.commands, self.sd.offs),
                         (RUNNING, [], 0))                   # nothing halts, nothing goes off
        self.battery(0)
        self.assertTrue(self.wait_for(lambda: self.sd.offs == 1))    # by her event 5
        n = len(self.commands)
        self.assertEqual(set(self.commands), {stp.POWER_OFF})
        time.sleep(0.3)
        self.assertEqual((len(self.commands), self.sd.offs), (n, 1))     # taken: no more of it
        self.assertEqual(State(self.state).read(), RUNNING)  # a clean stop: it leaves the mark

    def test_the_battery_in_a_halt(self):
        self.battery(18)
        time.sleep(0.3)
        self.her.sendto(bms(14), self.bata)
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 6))
        c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        c.bind(("127.0.0.1", 0))
        c.settimeout(2.0)
        c.sendto(btp.subscribe(1 << btp.P_EVENT, btp.RATE_32, btp.CLASS_128),
                 self.port.getsockname())
        c.recv(64)

        def told():
            return [p.data for p in btp.Frame.unpack(c.recv(1024)).packets]
        halted, low = told()                                 # both in one frame, once a second
        self.assertEqual((halted[1:3], low[1:3]), (bytes([btp.E_HALTED, 6]),
                                                   bytes([btp.E_BATTERY, 18])))
        self.assertEqual(low[3:7], btp.battery_detail(12800, -2000))
        self.assertNotEqual(halted[0], low[0])               # two events, each with its count
        self.assertEqual(told(), [halted, low])              # and repeated with it
        self.battery(0)
        while True:
            e = told()
            if e[1] != low:
                break
        self.assertEqual((e[0], e[1][1:3]), (halted, bytes([btp.E_BATTERY, 0])))
        self.assertTrue(self.wait_for(lambda: self.sd.offs == 1))    # halted, it goes off too
        self.assertEqual(State(self.state).read(), 6)
        c.close()

    def test_the_link_gone(self):
        time.sleep(0.2)
        self.assertEqual(State(self.state).read(), RUNNING)
        self.link.stop()                                     # up once, and it does not come back
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 8))

    def test_mamka_silent(self):
        time.sleep(0.3)
        self.answering = False
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 4))


class TestACleanStart(TestThroughTheLink):
    """The same, from a boot after a clean shutdown."""

    active = {"storoz.target"}

    def test_she_is_asked_for_the_suit_once_the_map_listens(self):
        self.assertTrue(self.wait_for(lambda: self.sd.isolated == ["suit.target"]))
        time.sleep(0.3)
        self.assertEqual((self.commands, os.path.exists(self.mark)), ([], False))
        self.sd.active.add("suit-map.service")
        self.assertTrue(self.wait_for(lambda: self.commands))
        time.sleep(0.3)
        self.assertEqual(self.commands, [6])                 # her event 5 came
        self.assertFalse(self.s.asking)


for _name in [n for n in dir(TestThroughTheLink) if n.startswith("test_")]:
    setattr(TestACleanStart, _name, None)                    # not run twice


if __name__ == "__main__":
    unittest.main()
