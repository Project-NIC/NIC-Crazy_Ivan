import os
import socket
import tempfile
import threading
import time
import unittest

import storoz                                      # noqa: F401, puts the protocol on the path
from storoz import State, Storoz, Watch, describe
from storoz.buttons import EV_KEY, EVENT, KEY_VOICECOMMAND, Hold, find
from storoz.core import limits, too_hot
from storoz.core import RUNNING
from mamkalink import Daemon
from ci import btp, stp
from suitsim import Mamka, Suit


class FakeSystemd:
    def __init__(self, active=()):
        self.active, self.isolated = set(active), []

    def is_active(self, unit):
        return unit in self.active

    def isolate(self, unit):
        self.isolated.append(unit)
        self.active = {unit}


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
        cycle = stp.cycle_datagram(9, [None], [stp.DATA2_LEN], [stp.event(stp.EV_BMS_ALARM, 4, 9)])
        self.assertEqual(w.datagram(cycle, 2.0), 6)          # in a cycle's seven places too
        self.assertIsNone(w.tick(4.9))
        self.assertEqual(w.tick(5.1), 4)                     # 3 s without a datagram of hers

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


class TestThroughTheLink(unittest.TestCase):
    """Storož, the link and the simulator's Mamka behind a UDP socket, on this machine."""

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
        self.sd = FakeSystemd({"suit.target"})
        self.state = os.path.join(self.d.name, "state")
        thermal = os.path.join(self.d.name, "thermal")
        self.temp = zone(thermal, 0, "npu-thermal", [("critical", 115000)], 70000)
        self.port = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   # as ci-btp.socket holds it
        self.port.bind(("127.0.0.1", 0))
        self.button = headband(self.d.name)
        hold = Hold(os.path.join(self.d.name, "sys"), os.path.join(self.d.name, "dev"),
                    hold_s=0.3)
        self.s = Storoz(self.sd, self.state, os.path.join(self.d.name, "clean"), path,
                        tick=0.05, silent_s=0.5, cycles_s=0.3, thermal=thermal, port=self.port,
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
        self.assertTrue(self.wait_for(lambda: self.mamka.regs.get(stp.REG_POWER) == 5))
        self.assertEqual(self.sd.isolated[-1], "suit.target")
        self.assertTrue(self.wait_for(lambda: self.s.reason == RUNNING))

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
        self.assertTrue(self.wait_for(lambda: self.mamka.regs.get(stp.REG_POWER) == 5))
        self.assertEqual(State(self.state).read(), RUNNING)
        self.assertEqual(self.sd.isolated[-1], "suit.target")
        self.assertTrue(self.wait_for(lambda: self.s.buttons.fd is None))

    def test_mamka_silent(self):
        time.sleep(0.3)
        self.answering = False
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 4))


if __name__ == "__main__":
    unittest.main()
