import os
import socket
import tempfile
import threading
import unittest
import urllib.parse
import urllib.request

import suitmap                                     # noqa: F401, puts the protocol on the path
from suitmap import JOINTS, Map, Seen
from suitmap.lists import IMU_PLACES, joint_values
from suitmap.link import Link, Udp, loopback
from suitmap.web import serve
from ci import stp
from suitsim import Mamka, Suit


def seen_of(suit: Suit) -> list[Seen]:
    return [Seen(u.uid.hex(), u.line, u.kind, u.ads, 0x0100) for u in suit.units]


class TestMap(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.d.name, "map.json")
        self.suit = Suit.standard(16)
        self.m = Map(self.path)
        self.m.bring_up(seen_of(self.suit))

    def tearDown(self):
        self.d.cleanup()

    def test_known_without_asking(self):
        by_uid = {u.uid.hex(): u for u in self.suit.units}
        known = {e.place: by_uid[e.uid].name for e in self.m.units.values() if e.place}
        self.assertEqual(known[4], "glove L")
        self.assertEqual(known[17], "head")
        self.assertEqual(known[18], "chest and abdomen")
        asked = self.m.questions()
        self.assertEqual(len(asked), 3 * 4 + 2)           # three modules a limb, line 7's two

    def test_answers_give_places_and_numbers(self):
        for q in self.m.questions():
            self.m.answer(q.uid, self.m.free_places(q.line)[0])
        self.assertEqual(self.m.questions(), [])
        numbers = [e.number for e in self.m.units.values()]
        self.assertEqual(len(numbers), len(set(numbers)))
        twos = sorted(n for n in numbers if n >> 5 == stp.T_TWO)
        self.assertEqual(twos, [stp.address(stp.T_TWO, k) for k in range(1, 17)])
        again = Map(self.path)                              # kept in the JSON
        self.assertEqual({u: e.place for u, e in again.units.items()},
                         {u: e.place for u, e in self.m.units.items()})

    def test_a_module_replaced(self):
        for q in self.m.questions():
            self.m.answer(q.uid, self.m.free_places(q.line)[0])
        old = next(e for e in self.m.units.values() if e.place == 2)
        seen = [s for s in seen_of(self.suit) if s.uid != old.uid]
        seen.append(Seen("aa" * 12, old.line, old.kind, old.ads, 0x0100))
        self.m.bring_up(seen)
        new = self.m.units["aa" * 12]
        self.assertEqual((new.place, new.confirmed), (2, False))
        self.assertNotEqual(new.number, old.number)      # its own, given at the bring-up
        self.assertEqual(new.number >> 5, old.number >> 5)
        again = Map(self.m.path)                         # kept over a restart
        again.bring_up(seen)
        again.confirm(new.uid)
        self.assertNotIn(old.uid, again.units)
        self.assertTrue(again.units[new.uid].confirmed)

    def test_a_module_moved_to_another_line(self):
        for q in self.m.questions():
            self.m.answer(q.uid, self.m.free_places(q.line)[0])
        moved = next(e for e in self.m.units.values() if e.place == 2)
        seen = [s if s.uid != moved.uid else Seen(s.uid, 2, s.kind, s.ads, s.firmware)
                for s in seen_of(self.suit)]
        self.m.bring_up(seen)
        self.assertEqual(self.m.units[moved.uid].place, 0)
        self.assertIn(moved.uid, [q.uid for q in self.m.questions()])

    def test_missing_kept_until_forgotten(self):
        gone = self.suit.units[0].uid.hex()
        self.m.bring_up([s for s in seen_of(self.suit) if s.uid != gone])
        self.assertIn(gone, self.m.units)
        self.m.forget(gone)
        self.assertNotIn(gone, self.m.units)
        with self.assertRaises(ValueError):
            self.m.forget(self.suit.units[1].uid.hex())

    def test_a_line_is_a_port_and_the_piece_is_set_by_hand(self):
        by_uid = {u.uid.hex(): u for u in self.suit.units}
        self.assertEqual(self.m.lines[1], 1)
        self.assertEqual(self.m.lines[8], 0)                # a reserve
        # line 1 and line 2 swapped by hand: the glove of line 1 is the right hand now
        self.m.set_piece(1, 2)
        self.m.set_piece(2, 1)
        known = {e.place: by_uid[e.uid].name for e in self.m.units.values() if e.place}
        self.assertEqual(known[8], "glove L")               # the unit of line 1, a limb whatever
        self.assertEqual(known[4], "glove R")               # its number
        self.assertEqual(self.m.free_places(1), [5, 6, 7])
        with self.assertRaises(ValueError):
            self.m.set_piece(1, 9)
        again = Map(self.path)                              # the lines kept in the JSON
        self.assertEqual(again.lines[1], 2)
        # a piece set where the units' places do not fit places them again
        self.m.set_piece(1, 3)                      # the left leg, where line 3's sock already is
        self.assertTrue(all(e.place == 0 for e in self.m.units.values()
                            if e.line == 1 and e.kind == stp.KIND_EMG))
        glove = next(e for e in self.m.units.values() if e.line == 1 and e.kind == stp.KIND_END)
        self.assertEqual(glove.place, 0)            # its place, 12, is the sock's: asked
        self.assertIn(glove.uid, [q.uid for q in self.m.questions()])
        self.assertEqual(self.m.free_places(1), [9, 10, 11])
        placed = next(e for e in self.m.units.values() if e.place)
        self.m.unplace(placed.uid)                  # "place again", by hand
        self.assertEqual(placed.place, 0)
        self.assertIn(placed.uid, [q.uid for q in self.m.questions()])

    def test_a_simple_headband_on_line_8(self):
        self.m.bring_up(seen_of(self.suit) + [Seen("bb" * 12, 8, stp.KIND_EMG, 1, 0x0100)])
        band = self.m.units["bb" * 12]
        self.assertEqual(band.place, 0)                      # asked: line 8 carries no piece
        self.assertIn(band.uid, [q.uid for q in self.m.questions()])
        self.assertEqual(self.m.free_places(8), sorted(set(range(1, 21)) -
                         {e.place for e in self.m.units.values() if e.place}))

    def test_one_bias_and_the_service_mode(self):
        a, b = [s.uid.hex() for s in self.suit.units[:2]]
        self.m.set(a, bias=True)
        self.m.set(b, bias=True)
        self.assertEqual([e.uid for e in self.m.units.values() if e.bias], [b])
        self.m.service = False
        with self.assertRaises(PermissionError):
            self.m.set(a, shield=1)
        with self.assertRaises(PermissionError):
            self.m.set_suit(imu_mode=1)

    def test_the_suit_settings_and_the_start_writes(self):
        mods = [e for e in self.m.units.values() if e.kind == stp.KIND_EMG]
        glove = next(e for e in self.m.units.values() if e.kind == stp.KIND_END)
        for e in mods + [glove]:
            self.assertEqual(e.shield, 1)                 # the strip's ground layers driven
        self.m.set_suit(imu_mode=1)
        with self.assertRaises(ValueError):
            self.m.set_suit(imu_mode=2)
        with self.assertRaises(ValueError):
            self.m.set_suit(chip="first", regs=bytes(24))
        mod = next(e for e in mods if e.number)
        self.m.set(mod.uid, bias=True)
        w = [stp.Frame.unpack(f) for f in self.m.start_writes(mod.uid)]
        self.assertEqual([x.unit for x in w], [mod.number] * 5)
        self.assertEqual([x.body[:3] for x in w[:3]],
                         [bytes([stp.CHIP_UNIT, stp.REG_BIAS, 1]),
                          bytes([stp.CHIP_UNIT, stp.REG_IMU_MODE, 1]),
                          bytes([stp.CHIP_UNIT, stp.REG_SHIELD, 1])])
        first, second = (stp.Registers.unpack(f) for f in self.m.start_writes(mod.uid)[3:])
        self.assertEqual((first.chip, first.reg, first.values[:4]),
                         (stp.CHIP_ADS, 0x01, bytes([0xC4, 0x00, 0xE8, 0x01])))
        self.assertEqual(first.values[12:14], b"\xff\xff")   # the first chip sums on RLDINV
        self.assertEqual((second.chip, second.values[12:14]), (stp.CHIP_ADS2, b"\x00\x00"))
        if glove.number:
            self.assertEqual(len(self.m.start_writes(glove.uid)), 4)   # one ADS1298
        again = Map(self.path)                            # kept in the file
        self.assertEqual((again.imu_mode, again.ads1298), (1, self.m.ads1298))
        self.assertEqual(again.units[mod.uid].bias, True)


class TestPage(unittest.TestCase):
    def test_the_page_and_an_answer(self):
        with tempfile.TemporaryDirectory() as d:
            m = Map(os.path.join(d, "map.json"))
            m.bring_up(seen_of(Suit.standard(4, gloves=False, socks=False, feet=False)))
            blinked = []
            server = serve(m, "127.0.0.1", 0, storoz=lambda: "running", blink=blinked.append)
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            url = f"http://127.0.0.1:{server.server_address[1]}"
            body = urllib.request.urlopen(url + "/").read().decode()
            self.assertIn("http-equiv=refresh content=2", body)
            self.assertIn("Storož: running", body)
            self.assertNotIn("<script", body)
            q = m.questions()[0]
            for path, form in (("/ask", {"uid": q.uid}),
                               ("/answer", {"uid": q.uid, "place": m.free_places(q.line)[0]})):
                data = urllib.parse.urlencode(form).encode()
                urllib.request.urlopen(url + path, data)
            self.assertEqual(blinked, [q.uid, None])
            self.assertTrue(m.units[q.uid].place)
            server.shutdown()
            server.server_close()


class TestLists(unittest.TestCase):
    def test_every_joint_has_its_bones(self):
        bones = {b for places in IMU_PLACES.values() for b in places}
        for j in JOINTS:
            self.assertIn(j.parent, bones, j.name)
            self.assertIn(j.child, bones, j.name)
        self.assertLessEqual(len(joint_values()), 127)
        for _, _, lo, hi in joint_values():
            self.assertTrue(-128 <= lo < hi <= 127)

    def test_imu_places_match_the_units(self):
        from suitmap.lists import PLACES
        by_name = {v: k for k, v in PLACES.items()}
        for u in Suit.standard(16).units:
            name = u.name
            for short, side in ((" L", "left "), (" R", "right ")):
                if name.endswith(short):
                    name = side + name[:-2].replace("glove", "hand").replace("sock", "foot")
            self.assertEqual(len(IMU_PLACES[by_name[name]]), u.imus, u.name)


if __name__ == "__main__":
    unittest.main()


class TestLink(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.suit = Suit.standard(16)
        self.mamka = Mamka(self.suit.units)
        self.m = Map(os.path.join(self.d.name, "map.json"))
        self.link = Link(self.m, *loopback(self.mamka))
        self.seen = self.link.bring_up()

    def tearDown(self):
        self.d.cleanup()

    def test_a_bring_up_through_mamka(self):
        self.assertEqual(self.link.problems, [])
        self.assertEqual(len(self.seen), 20)
        by_uid = {u.uid.hex(): u for u in self.suit.units}
        for s in self.seen:                     # the unit holds the number the map gave it
            u, e = by_uid[s.uid], self.m.units[s.uid]
            self.assertEqual((u.number, s.line, s.kind, s.ads), (e.number, u.line, u.kind, u.ads))
            self.assertIn("reset by the supply", s.diagnostics["start"])
            self.assertEqual(s.diagnostics["the run before"], "the supply")
        self.assertEqual(len(self.link.order), 20)
        self.assertEqual([(line, slot) for line, slot, _ in self.link.order],
                         sorted((u.line, u.slot) for u in self.suit.units))
        self.assertEqual(self.m.units[self.suit.unit("glove L").uid.hex()].place, 4)
        head = self.suit.unit("head")                   # its settings written
        self.assertEqual(head.regs[(stp.CHIP_UNIT, stp.REG_SHIELD)], 1)
        self.assertEqual(bytes(head.regs[(stp.CHIP_ADS2, 0x01 + i)] for i in range(25)),
                         self.m.ads1298["second"])

    def test_numbers_kept_over_a_restart_and_the_led(self):
        before = {u: e.number for u, e in self.m.units.items()}
        self.mamka.units.pop()                          # a sock unplugged
        self.link.bring_up(again=True)                  # the lines off and on, found again
        self.assertEqual((self.link.problems, len(self.m.present)), ([], 19))
        for u in self.mamka.units:
            self.assertEqual(u.number, before[u.uid.hex()])
        q = self.m.questions()[0]
        self.link.blink(q.uid)
        unit = next(u for u in self.mamka.units if u.uid.hex() == q.uid)
        self.assertEqual(unit.regs[(stp.CHIP_UNIT, stp.REG_LED)], 1)
        self.link.blink(None)
        self.assertEqual(unit.regs[(stp.CHIP_UNIT, stp.REG_LED)], 0)

    def test_over_udp(self):
        """The same bring-up over UDP on this machine: the simulator's Mamka behind a socket."""
        her = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        her.bind(("127.0.0.1", 0))
        udp = Udp("127.0.0.1", 0, "127.0.0.1", her.getsockname()[1])
        bata = udp.s.getsockname()
        mamka = Mamka(Suit.standard(4, gloves=False, socks=False).units)

        def serve():
            her.settimeout(0.5)
            try:
                while True:
                    d, _ = her.recvfrom(2048)
                    for up in mamka.down(d):
                        her.sendto(up, bata)
            except (TimeoutError, OSError):
                pass

        t = threading.Thread(target=serve)
        t.start()
        m = Map(os.path.join(self.d.name, "udp.json"))
        link = Link(m, udp.send, udp.receive, patience=2)
        try:
            seen = link.bring_up(again=True)
        finally:
            udp.close()
            t.join()
            her.close()
        self.assertEqual((link.problems, len(seen)), ([], 4))
        self.assertTrue(all(u.number for u in mamka.units))
