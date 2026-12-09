import json
import os
import socket
import tempfile
import threading
import time
import unittest

import reader                                      # noqa: F401, puts the protocol on the path
from reader import HOLD, Cycles, Reader
from ci import stp
from mamkalink import Daemon
from suitsim import Mamka, Suit


def units_of(suit) -> dict[int, tuple[int, int]]:
    return {u.number: (u.kind, u.imus) for u in suit.units}


class TestCycles(unittest.TestCase):
    """Her cycles from the simulator's suit, handed over in another order or not at all."""

    def setUp(self):
        self.suit = Suit.standard(4, gloves=False, socks=False)
        self.seen = []
        self.c = Cycles(units_of(self.suit), lambda c, frames: self.seen.append((c, set(frames))))

    def take(self, d):
        kind, cycle, payload = stp.parse_datagram(d)
        self.c.take(kind, cycle, payload)

    def test_in_order_and_steps(self):
        for _ in range(64):
            self.take(self.suit.cycle())
        self.assertEqual([c for c, _ in self.seen], list(range(64)))
        self.assertEqual(self.seen[0][1], {u.number for u in self.suit.units})
        self.assertEqual(self.c.count["cycles"], 64)
        self.assertGreater(self.c.count["steps"], 0)
        self.assertEqual((self.c.count["lost"], self.c.count["empty"]), (0, 0))

    def test_a_jump_asked_again_and_lost_after_hold(self):
        ds = [self.suit.cycle() for _ in range(10)]
        for d in ds[:3] + ds[5:]:
            self.take(d)                                       # 3 and 4 missing
        self.assertEqual([stp.parse_send_again(f) for f in self.c.requests()], [(3, 2)])
        self.assertEqual(self.c.requests(), [])
        self.assertEqual([c for c, _ in self.seen], [0, 1, 2])
        self.take(bytes([stp.D_AGAIN]) + ds[3][1:])            # 3 sent again
        self.assertEqual([c for c, _ in self.seen], [0, 1, 2, 3])
        for _ in range(HOLD):
            self.take(self.suit.cycle())                       # 4 never comes
        self.assertEqual(self.c.count["lost"], 1)
        self.assertEqual(self.c.count["again"], 1)
        self.assertEqual([c for c, _ in self.seen][:6], [0, 1, 2, 3, 5, 6])


class TestThroughTheLink(unittest.TestCase):
    """The reader, the link and the simulator's Mamka behind a UDP socket, the units numbered by
    a bring-up as the map keeps them."""

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.her = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.her.bind(("127.0.0.1", 0))
        path = os.path.join(self.d.name, "link.sock")
        self.link = Daemon(path, "127.0.0.1", 0, "127.0.0.1", self.her.getsockname()[1])
        self.bata = self.link.udp.getsockname()
        units = Suit.standard(3, gloves=False, socks=False).units
        self.mamka = Mamka(units, where={u.number: u.line for u in units})
        self.map = os.path.join(self.d.name, "map.json")
        with open(self.map, "w") as f:
            json.dump({"units": {u.uid.hex(): {"uid": u.uid.hex(), "line": u.line, "kind": u.kind,
                                               "number": u.number} for u in units}}, f)
        self.lost = set()                              # cycles that do not reach Baťa
        self.up = True
        self.threads = [threading.Thread(target=self.link.serve),
                        threading.Thread(target=self.serve_her)]
        for t in self.threads:
            t.start()

    def serve_her(self):
        """Her side: Baťa's datagrams answered, and a cycle every 2 ms while measuring."""
        self.her.settimeout(0.002)
        while self.up:
            try:
                d, _ = self.her.recvfrom(2048)
                for up in self.mamka.down(d):
                    self.her.sendto(up, self.bata)
            except (TimeoutError, OSError):
                pass
            for c in self.mamka.tick():
                if stp.parse_datagram(c)[1] not in self.lost:
                    self.her.sendto(c, self.bata)

    def tearDown(self):
        self.link.stop()
        self.up = False
        for t in self.threads:
            t.join()
        self.her.close()
        self.d.cleanup()

    def test_started_read_in_order_and_stopped(self):
        self.lost = {40, 41}
        r = Reader(self.map, os.path.join(self.d.name, "link.sock"), report_s=0.2)
        t = threading.Thread(target=r.serve)
        t.start()
        end = time.monotonic() + 5.0
        while (r.cycles is None or r.cycles.count["cycles"] < 120) and time.monotonic() < end:
            time.sleep(0.02)
        r.stop()
        t.join()
        self.assertEqual(sorted(r.ready), sorted(u.uid.hex() for u in self.mamka.units))
        self.assertEqual(r.problems, [])
        self.assertGreaterEqual(r.cycles.count["cycles"], 120)
        self.assertEqual(r.cycles.count["lost"], 0)
        self.assertEqual(r.cycles.count["again"], 2)              # 40 and 41 from her ring
        end = time.monotonic() + 2.0
        while self.mamka.measuring and time.monotonic() < end:
            time.sleep(0.02)
        self.assertFalse(self.mamka.measuring)                    # *stop* at the end

    def test_her_power_command_ends_measuring_not_the_reader(self):
        r = Reader(self.map, os.path.join(self.d.name, "link.sock"), report_s=0.2)
        t = threading.Thread(target=r.serve)
        t.start()
        end = time.monotonic() + 5.0
        while not r.measuring and time.monotonic() < end:
            time.sleep(0.02)
        r.datagram(stp.frames_datagram([stp.event(stp.EV_POWER, 3, 0)]))
        alive = (r.measuring, r.running)
        r.stop()
        t.join()
        self.assertEqual(alive, (False, True))                    # a new bring-up first

    def test_nobody_ready_fails(self):
        m = {"units": {"ff" * 12: {"uid": "ff" * 12, "line": 1, "kind": 1, "number": 0x7F}}}
        with open(self.map, "w") as f:
            json.dump(m, f)
        r = Reader(self.map, os.path.join(self.d.name, "link.sock"), report_s=0.2)
        self.assertFalse(r.serve())
        self.assertFalse(self.mamka.measuring)                    # no *start* sent


if __name__ == "__main__":
    unittest.main()
