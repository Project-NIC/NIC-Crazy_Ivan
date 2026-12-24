import os
import socket
import struct
import tempfile
import threading
import time
import unittest
from unittest import mock

import output                                      # noqa: F401, puts the protocol on the path
from output import Output
from ci import btp, port, stp
from mamkalink import Daemon
from suitsim import Mamka, Suit


def client(to, types: int, cls: int = btp.CLASS_128):
    """A subscriber on this machine; its subscribe sent and the answer back."""
    c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    c.bind(("127.0.0.1", 0))
    c.settimeout(2.0)
    c.sendto(btp.subscribe(types, btp.RATE_32, cls), to)
    return c


def frames(c, n: int) -> list[btp.Frame]:
    return [btp.Frame.unpack(c.recv(1024)) for _ in range(n)]


def block(soc: int, pack_mv: int = 13205, current_ma: int = -1999, alarms: int = 0) -> bytes:
    """Her chip 0x04 as she answers a read of it."""
    ask = stp.read(stp.MAMKA, stp.CHIP_BMS, 0, stp.BMS_LEN)
    values = stp.bms_block([3300] * 4, pack_mv, current_ma, [250] * 3, alarms, soc, 120 * soc)
    return stp.frames_datagram([stp.read_answer(stp.Frame.unpack(ask), values)])


def nothing(c) -> bool:
    c.settimeout(0.2)
    try:
        c.recv(1024)
        return False
    except TimeoutError:
        return True


class TestOutput(unittest.TestCase):
    """The service alone, its port on this machine, her datagrams handed to it."""

    def setUp(self):
        self.now = [100.0]
        self.port = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.port.bind(("127.0.0.1", 0))
        self.o = Output(self.port, link="/nonexistent", clock=lambda: self.now[0])
        self.events = client(self.port.getsockname(), 1 << btp.P_EVENT)
        self.snap = client(self.port.getsockname(), 1 << btp.P_SNAPSHOT)
        time.sleep(0.05)
        self.o.subscribers.hear(self.now[0])

    def tearDown(self):
        for s in (self.port, self.events, self.snap):
            s.close()

    def test_answered_as_bata_answers(self):
        self.assertEqual(self.events.recv(64), btp.subscribe(1 << btp.P_EVENT, btp.RATE_32, 0))
        self.assertEqual(self.snap.recv(64), btp.subscribe(1 << btp.P_SNAPSHOT, btp.RATE_32,
                                                           btp.CLASS_256))   # the snapshot's 256

    def test_her_events_and_alive(self):
        self.events.recv(64)
        self.snap.recv(64)
        self.o.datagram(stp.frames_datagram([stp.event(stp.EV_PRESSED, 3, 1234)]))
        f = frames(self.events, 1)[0]
        self.assertEqual((f.sample, f.cls), (1234, btp.CLASS_128))
        self.assertEqual(f.packets[0].data, bytes([1, btp.E_PRESSED, 3, 0, 0, 0, 0, 0]))
        self.o.datagram(block(50, alarms=1 << 14))
        self.assertEqual(self.o.pack, (13205, -1999))
        self.o.datagram(stp.cycle_datagram(2000, [None], [stp.DATA2_LEN],
                                           [stp.event(stp.EV_BMS_ALARM, 14, 1999)]))
        f = frames(self.events, 1)[0]
        self.assertEqual(f.sample, 1999)                          # the event's own cycle
        self.assertEqual(f.packets[0].data[:3], bytes([2, btp.E_BMS, 14]))
        self.assertEqual(struct.unpack_from("<Hh", f.packets[0].data, 3), (1320, -199))
        self.o.datagram(stp.cycle_datagram(1999, [None], [stp.DATA2_LEN],
                                           [stp.event(stp.EV_BMS_ALARM, 14, 1999)], again=True))
        self.o.datagram(stp.frames_datagram([stp.event(stp.EV_POWER, 1, 2001)]))
        self.assertTrue(nothing(self.events))                     # no CI-BTP event for it
        self.o.datagram(stp.frames_datagram([stp.event(stp.EV_STOPPED, 0, 70000)]))
        f = frames(self.events, 1)[0]
        self.assertEqual(f.sample, 70000)
        self.assertEqual(f.packets[0].data, bytes([3, btp.E_STOP, 0]) + struct.pack("<Ix", 70000))
        self.assertTrue(nothing(self.snap))                       # no events asked for
        self.o.one_pass()                                         # the link not there: no harm
        f = frames(self.snap, 1)[0]
        self.assertEqual((f.kind, f.sample, f.cls), (btp.KIND_ALIVE, 2000, btp.CLASS_256))
        self.assertTrue(nothing(self.events))                     # it had an event this second
        self.o.one_pass()
        self.assertEqual(frames(self.events, 1)[0].kind, btp.KIND_ALIVE)

    def test_the_battery_low(self):
        self.events.recv(64)
        self.snap.recv(64)

        def one(c):
            """The one packet of the next frame: its count, what and which, and the detail."""
            p, = frames(c, 1)[0].packets
            return tuple(p.data[:3]), p.data[3:]
        for soc in (21, 20, 20):
            self.o.datagram(block(soc))
        self.o.one_pass()
        self.assertEqual(frames(self.events, 1)[0].kind, btp.KIND_ALIVE)
        self.o.datagram(block(20))                                # the third at 20 % in a row
        low = ((1, btp.E_BATTERY, 20), btp.battery_detail(13205, -1999) + b"\0")
        self.o.one_pass()
        self.assertEqual(one(self.events), low)
        self.o.datagram(stp.frames_datagram([stp.event(stp.EV_PRESSED, 3, 1234)]))
        self.assertEqual(one(self.events)[0], (2, btp.E_PRESSED, 3))
        self.o.datagram(block(19))
        self.o.one_pass()
        self.assertEqual(one(self.events), low)                   # again, the same event
        late = client(self.port.getsockname(), 1 << btp.P_EVENT)
        time.sleep(0.05)
        self.o.subscribers.hear(self.now[0])
        late.recv(64)
        self.o.one_pass()
        self.assertEqual(one(late), low)                          # who came later hears it too
        for _ in range(3):
            self.o.datagram(block(0, pack_mv=12600, current_ma=-3000))
        self.o.one_pass()
        self.assertEqual(one(late), ((3, btp.E_BATTERY, 0), btp.battery_detail(12600, -3000)
                                     + b"\0"))
        self.assertEqual({f.kind for f in frames(self.snap, 4)}, {btp.KIND_ALIVE})
        late.close()

    def test_a_subscriber_lapses(self):
        self.events.recv(64)
        self.snap.recv(64)
        self.now[0] += port.KEEP_S + 0.1
        self.o.one_pass()
        self.assertTrue(nothing(self.events))
        self.assertEqual(self.o.subscribers.who, {})

    def test_packets_in_as_few_frames_as_hold_them(self):
        ps = [btp.event(i, btp.E_PRESSED, 0) for i in range(12)]     # 12 × 16 B
        self.assertEqual([len(f.packets) for f in port.frames(7, ps, btp.CLASS_128)], [7, 5])
        self.assertEqual([len(f.packets) for f in port.frames(7, ps, btp.CLASS_256)], [12])


class TestThroughTheLink(unittest.TestCase):
    """The service, the link and the simulator's Mamka behind a UDP socket, on this machine."""

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.her = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.her.bind(("127.0.0.1", 0))
        path = os.path.join(self.d.name, "link.sock")
        self.link = Daemon(path, "127.0.0.1", 0, "127.0.0.1", self.her.getsockname()[1])
        self.bata = self.link.udp.getsockname()
        self.mamka = Mamka(Suit.standard(2, gloves=False, socks=False).units)
        self.port = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.port.bind(("127.0.0.1", 0))
        self.o = Output(self.port, path, tick=0.1)
        self.up = True
        self.threads = [threading.Thread(target=self.link.serve),
                        threading.Thread(target=self.serve_her),
                        threading.Thread(target=self.o.serve)]
        for t in self.threads:
            t.start()

    def serve_her(self):
        self.her.settimeout(0.1)
        while self.up:
            try:
                d, _ = self.her.recvfrom(2048)
            except (TimeoutError, OSError):
                continue
            for up in self.mamka.down(d):
                self.her.sendto(up, self.bata)

    def tearDown(self):
        self.o.stop()
        self.link.stop()
        self.up = False
        for t in self.threads:
            t.join()
        self.her.close()
        self.port.close()
        self.d.cleanup()

    def test_alive_the_bms_read_and_her_event(self):
        c = client(self.port.getsockname(), 1 << btp.P_EVENT)
        self.assertEqual(len(c.recv(64)), 8)
        self.assertEqual([f.kind for f in frames(c, 2)], [btp.KIND_ALIVE] * 2)
        end = time.monotonic() + 2.0
        while self.o.pack == (0, 0) and time.monotonic() < end:
            time.sleep(0.02)
        self.assertEqual(self.o.pack, (13200, -2000))             # the simulator's battery
        self.her.sendto(stp.frames_datagram([stp.event(stp.EV_BMS_ALARM, 7, 4321)]), self.bata)
        while True:
            f = frames(c, 1)[0]
            if f.kind == btp.KIND_PACKETS:
                break
        self.assertEqual(f.sample, 4321)
        self.assertEqual(f.packets[0].data, bytes([1, btp.E_BMS, 7]) + struct.pack("<Hhx", 1320,
                                                                                      -200))
        c.close()


if __name__ == "__main__":
    unittest.main()
