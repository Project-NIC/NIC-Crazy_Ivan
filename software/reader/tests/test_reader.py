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

    def test_the_first_cycles_lost_are_asked_for_too(self):
        ds = [self.suit.cycle() for _ in range(4)]
        self.take(ds[3])                                       # 0 to 2 never came
        self.assertEqual([stp.parse_send_again(f) for f in self.c.requests()], [(0, 3)])
        self.assertEqual(self.seen, [])
        for d in ds[:3]:
            self.take(bytes([stp.D_AGAIN]) + d[1:])
        self.assertEqual([c for c, _ in self.seen], [0, 1, 2, 3])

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
        self.mamka = Mamka(units)
        self.path = os.path.join(self.d.name, "link.sock")
        self.up_file = os.path.join(self.d.name, "units.json")
        self.brought_up()
        self.readers = []
        self.lost = set()                              # cycles that do not reach Baťa
        self.up = True
        self.threads = [threading.Thread(target=self.link.serve),
                        threading.Thread(target=self.serve_her)]
        for t in self.threads:
            t.start()

    def brought_up(self, units=None):
        """A bring-up's end: the units numbered and the map's file, renamed over the old."""
        for i, u in enumerate(self.mamka.units, 1):
            u.number = stp.address(stp.T_TWO, i)
        self.mamka.where = {u.number: u.line for u in self.mamka.units}
        with open(self.up_file + ".tmp", "w") as f:
            json.dump({"units": [{"uid": u.uid.hex(), "line": u.line, "kind": u.kind,
                                  "number": u.number} for u in
                                 (self.mamka.units if units is None else units)],
                       "order": []}, f)
        os.replace(self.up_file + ".tmp", self.up_file)

    def reading(self, **kw):
        """A reader in a thread of its own; what `serve` gave, once it has ended, in `gave`."""
        r = Reader(self.up_file, self.path, report_s=0.2, **kw)
        self.gave = []
        t = threading.Thread(target=lambda: self.gave.append(r.serve()))
        t.start()
        self.readers.append((r, t))
        return r, t

    def wait_for(self, what, seconds=5.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end and not what():
            time.sleep(0.01)
        self.assertTrue(what())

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
        for r, t in self.readers:
            r.stop()
            t.join()
        self.link.stop()
        self.up = False
        for t in self.threads:
            t.join()
        self.her.close()
        self.d.cleanup()

    def test_started_read_in_order_and_stopped(self):
        self.lost = {0, 1, 40, 41}                                # the first two among them
        r, t = self.reading()
        self.wait_for(lambda: r.cycles is not None and r.cycles.count["cycles"] >= 120)
        r.stop()
        t.join()
        self.assertEqual(sorted(r.ready), sorted(u.uid.hex() for u in self.mamka.units))
        self.assertEqual((r.problems, self.gave), ([], [True]))
        self.assertEqual(r.cycles.count["lost"], 0)
        self.assertEqual(r.cycles.count["again"], 4)              # from her ring
        self.wait_for(lambda: not self.mamka.measuring)           # *stop* at the end

    def test_a_start_lost_goes_again(self):
        down, lost = self.mamka.down, []

        def lose_the_first(d):
            if not lost and any(f[1] == stp.K_START for f in
                                stp.parse_frames(stp.parse_datagram(d)[2])):
                lost.append(d)
                return []
            return down(d)
        self.mamka.down = lose_the_first
        r, t = self.reading(taken_s=0.2)
        self.wait_for(lambda: r.measuring)
        self.assertEqual(len(lost), 1)
        self.wait_for(lambda: r.cycles.count["cycles"] > 10)
        r.stop()
        t.join()

    def test_one_that_does_not_answer_keeps_nobody_waiting_too_long(self):
        asked = {u.number: [] for u in self.mamka.units}          # when each heard *get ready*

        def heard(u, hear):
            def one(frame):
                if frame[:2] == bytes([u.number, stp.K_GET_READY]):
                    asked[u.number].append(time.monotonic())
                    if u is silent:
                        return None
                    if u is lacking:
                        return stp.result(stp.Frame.unpack(frame), stp.READY_IMU_MISSING)
                return hear(frame)
            return one
        silent, lacking, well = self.mamka.units
        for u in self.mamka.units:
            u.hear = heard(u, u.hear)
        r, t = self.reading()
        self.wait_for(lambda: r.measuring)
        started = time.monotonic()
        self.assertEqual([len(a) for a in asked.values()], [2, 2, 2])  # to each once more
        self.assertLess(started - asked[well.number][-1], 1.0)    # inside its wait for *start*
        self.assertEqual(sorted(r.ready), sorted(u.uid.hex() for u in (lacking, well)))
        self.assertEqual(sorted(r.problems), sorted([
            f"{silent.uid.hex()[-4:].upper()}: not ready, no answer",
            f"{lacking.uid.hex()[-4:].upper()}: an IMU missing"]))
        self.assertIn(lacking.number, r.cycles.assemblers)        # its other IMUs' steps taken
        r.stop()
        t.join()

    def test_a_new_bring_up_starts_it_anew(self):
        r, t = self.reading()
        self.wait_for(lambda: r.measuring and r.cycles.count["cycles"] > 10)
        first = r.cycles
        self.her.sendto(stp.frames_datagram([stp.event(stp.EV_POWER, stp.POWER_AGAIN, 0)]),
                        self.bata)
        self.wait_for(lambda: not r.measuring)
        self.assertTrue(r.running)                                # it waits, and does not end
        self.mamka.measuring = False
        for u in self.mamka.units:
            u.restart()                                           # the service mode, numbered anew
        self.brought_up()
        self.wait_for(lambda: r.measuring and r.cycles is not first
                      and r.cycles.count["cycles"] > 10)
        r.stop()
        t.join()
        self.assertEqual(self.gave, [True])

    def test_her_event_5_in_a_cycle_is_seen(self):
        r = Reader(self.up_file, self.path)
        r.cycles, r.measuring = Cycles({}), True
        r.datagram(stp.cycle_datagram(0, [None], [stp.DATA2_LEN],
                                      [stp.event(stp.EV_POWER, stp.POWER_ON, 0)]))
        self.assertFalse(r.measuring)

    def test_a_reader_that_died_reads_on(self):
        a = Reader(self.up_file, self.path)
        self.assertTrue(a.keep_up())
        a.link.close()                                            # gone without its *stop*
        r, t = self.reading()
        self.wait_for(lambda: r.measuring and r.cycles.count["cycles"] > 10)
        self.assertGreater(r.cycles.next, r.cycles.count["cycles"])   # from the cycle that came
        self.assertEqual(r.cycles.count["lost"], 0)
        r.stop()
        t.join()

    def test_a_stopped_suit_is_brought_up_anew(self):
        r, t = self.reading()
        self.wait_for(lambda: r.measuring)
        r.stop()                                                  # in order: *stop* sent
        t.join()
        self.wait_for(lambda: not self.mamka.measuring)
        r, t = self.reading(again_s=0.5)
        self.wait_for(lambda: r.again is not None)
        self.assertIsNone(self.mamka.regs.get(stp.REG_POWER))     # Storož may ask first
        self.wait_for(lambda: self.mamka.regs.get(stp.REG_POWER) == stp.POWER_AGAIN)
        self.assertFalse(r.measuring)
        self.brought_up()                                         # as the map would
        self.wait_for(lambda: r.measuring and r.cycles.count["cycles"] > 10)

    def test_nobody_ready_or_no_bring_up_fails(self):
        ghost = Suit.standard(1, gloves=False, socks=False).units[0]
        ghost.uid, ghost.number = b"\xff" * 12, 0x7F
        self.brought_up([ghost])
        r = Reader(self.up_file, self.path)
        self.assertFalse(r.serve())
        self.assertFalse(self.mamka.measuring)                    # no *start* sent
        os.unlink(self.up_file)
        r = Reader(self.up_file, self.path, up_s=0.3)
        self.assertFalse(r.serve())


if __name__ == "__main__":
    unittest.main()
