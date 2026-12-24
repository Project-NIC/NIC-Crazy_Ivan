import json
import os
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

import suitmap                                     # noqa: F401, puts the protocol on the path
from suitmap import JOINTS, Map, Seen
from suitmap.lists import IMU_PLACES, joint_values
from suitmap.link import Hands, Link, Simulated, read_up
from suitmap.web import line_page, page, serve
from ci import stp
from suitsim import Mamka, Suit

# without NIC-SDK beside the repository the map says so, and reads everything but the boot logs
NO_BOOT = [] if stp.bootlog else ["the boot logs not read: NIC-SDK's tools/bootlog.py not found"]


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

    def drivers(self) -> list[str]:
        return [e.uid for e in self.m.units.values() if e.bias]

    def test_one_bias_and_the_modes(self):
        a, b = [s.uid.hex() for s in self.suit.units[:2]]
        self.assertTrue(self.m.no_bias())                 # none by default: the page asks
        self.m.set(a, bias=True)
        self.m.set(b, bias=True)
        self.assertEqual(self.drivers(), [b])
        self.assertFalse(self.m.no_bias())
        self.assertEqual(self.m.mode, "service")
        self.m.cycled()                                   # a cycle of hers
        self.assertEqual(self.m.mode, "measuring")
        with self.assertRaises(PermissionError):
            self.m.set(a, shield=1)
        with self.assertRaises(PermissionError):
            self.m.set_suit(imu_mode=1)
        self.m.still()                                    # her event 7: the active mode still
        self.assertEqual(self.m.mode, "stopped")
        self.m.set(a, shield=0)
        self.m.down()                                     # the lines off
        self.assertEqual(self.m.mode, "service")

    def test_the_bias_moves_and_is_never_copied(self):
        for q in self.m.questions():
            self.m.answer(q.uid, self.m.free_places(q.line)[0])
        old = next(e for e in self.m.units.values() if e.place == 2)
        self.m.set(old.uid, bias=True)
        others = [s for s in seen_of(self.suit) if s.uid != old.uid]
        new = Seen("aa" * 12, old.line, old.kind, old.ads, 0x0100)
        self.m.bring_up(others + [new])                   # replaced: the new one drives
        self.assertEqual(self.drivers(), [new.uid])
        self.m.bring_up(seen_of(self.suit) + [new])       # the old one back beside it
        self.assertEqual(self.drivers(), [new.uid])
        self.m.unplace(new.uid)                           # placed again: gives it up
        self.assertEqual(self.drivers(), [])
        self.assertTrue(self.m.no_bias())

    def test_a_driving_module_missing_is_asked_about(self):
        first = self.suit.units[0].uid.hex()
        self.m.set(first, bias=True)
        self.m.bring_up([s for s in seen_of(self.suit) if s.uid != first])
        self.assertEqual((self.drivers(), self.m.no_bias()), ([first], True))
        other = self.suit.units[1].uid.hex()
        self.m.set(other, bias=True)                      # chosen: the missing one's is gone
        self.m.bring_up(seen_of(self.suit))
        self.assertEqual((self.drivers(), self.m.no_bias()), ([other], False))

    def test_two_drivers_in_the_file(self):
        with open(self.path) as f:
            kept = json.load(f)
        for u in self.suit.units[:3]:
            kept["units"][u.uid.hex()]["bias"] = True     # as a hand over SSH could leave it
        with open(self.path, "w") as f:
            json.dump(kept, f)
        self.m = Map(self.path)
        gone = self.suit.units[0].uid.hex()
        self.m.bring_up([s for s in seen_of(self.suit) if s.uid != gone])
        self.assertEqual(self.drivers(), [self.suit.units[1].uid.hex()])

    def test_nothing_forgotten_while_nothing_is_up(self):
        self.m.down()
        with self.assertRaises(ValueError):
            self.m.forget(self.suit.units[0].uid.hex())
        self.assertNotIn("forget", page(self.m, "running"))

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
    """The page over HTTP, the simulator's Mamka behind it, the listener in a thread of its own."""

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.mamka = Mamka(Suit.standard(4, gloves=False, socks=False, feet=False).units)
        self.m = Map(os.path.join(self.d.name, "map.json"))
        way = Simulated(self.mamka).way
        self.link = Link(self.m, *way())
        self.server = serve(self.m, "127.0.0.1", 0, storoz=lambda: "running",
                            hands=Hands(self.m, way))
        self.threads = [threading.Thread(target=self.link.serve),
                        threading.Thread(target=self.server.serve_forever)]
        for t in self.threads:
            t.start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.wait_for(lambda: len(self.m.present) == 4)

    def tearDown(self):
        self.link.stop()
        self.server.shutdown()
        self.server.server_close()
        for t in self.threads:
            t.join()
        self.d.cleanup()

    def wait_for(self, what, seconds=5.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end and not what():
            time.sleep(0.01)
        self.assertTrue(what())

    def get(self, path):
        return urllib.request.urlopen(self.url + path).read().decode()

    def post(self, path, **form):
        """The page the browser lands on."""
        r = urllib.request.urlopen(self.url + path, urllib.parse.urlencode(form).encode())
        return r.url[len(self.url):], r.read().decode()

    def test_the_page_and_an_answer(self):
        body = self.get("/")
        self.assertIn("http-equiv=refresh content=2", body)
        self.assertIn("Storož: running", body)
        self.assertNotIn("<script", body)
        self.assertNotIn("<select", body)                 # no choice on a page that reloads
        q = self.m.questions()[0]
        unit = next(u for u in self.mamka.units if u.uid.hex() == q.uid)
        self.assertIn(f"/place?uid={q.uid}", body)
        self.assertNotIn("http-equiv=refresh", self.get(f"/place?uid={q.uid}"))
        at, body = self.post("/ask", uid=q.uid)
        self.assertEqual(at, f"/place?uid={q.uid}")       # and stays on the choice
        self.assertIn("its LED blinks", body)
        self.assertEqual(unit.regs[(stp.CHIP_UNIT, stp.REG_LED)], 1)
        self.post("/answer", uid=q.uid, place=self.m.free_places(q.line)[0])
        self.assertEqual(unit.regs[(stp.CHIP_UNIT, stp.REG_LED)], 0)
        self.assertTrue(self.m.units[q.uid].place)
        for path in ("/nothing", "/line?line=9", "/place?uid=ff"):
            with self.assertRaises(urllib.error.HTTPError):
                self.get(path)

    def test_the_piece_of_now_is_chosen_first(self):
        self.assertIn("<option value=1 selected>1 left arm", self.get("/line?line=1"))
        self.post("/line", line=1, piece=2)
        self.assertIn("<option value=2 selected>2 right arm", line_page(self.m, 1))
        self.assertIn("<option value=0 selected>0 open", line_page(self.m, 8))

    def test_the_problems_and_the_bias_are_said(self):
        self.assertIn("Which module drives the bias?", self.get("/"))
        self.post("/set", uid=next(iter(self.m.units)), bias=1)
        self.assertNotIn("Which module drives the bias?", self.get("/"))
        self.m.problems.append("AB12: no answer to assign")
        self.assertIn("<p class=wrong>AB12: no answer to assign</p>", self.get("/"))

    def test_brought_up_again_by_a_button(self):
        before = {u.uid: u.number for u in self.mamka.units}
        fell = self.link.fell
        self.post("/again")
        self.wait_for(lambda: self.link.fell == fell + 1 and len(self.m.present) == 4)
        self.assertEqual({u.uid: u.number for u in self.mamka.units}, before)
        lost = self.mamka.units[1]
        lost.restart()                                    # as after its firmware's update
        self.post("/find")                                # *discover* alone, nothing powered off
        self.wait_for(lambda: lost.number == before[lost.uid])
        self.assertEqual((self.link.fell, len(self.m.present)), (fell + 1, 4))
        self.mamka.down(stp.frames_datagram([stp.start(0)]))
        for running in (True, False):                     # measuring, then stopped
            self.mamka.measuring = running
            with self.assertRaises(urllib.error.HTTPError):
                self.post("/find")                        # the service mode only

    def test_the_bus_test(self):
        poor = self.mamka.units[2]
        hear = poor.hear

        def damaged(frame):                               # a cable that damages every tenth frame
            if frame[1] == stp.K_BUS_TEST and int.from_bytes(frame[2:4], "little") % 10 == 9:
                frame = frame[:20] + bytes([frame[20] ^ 0x81]) + frame[21:]
            return hear(frame)
        poor.hear = damaged
        at, body = self.post("/test", seconds=1)
        self.assertEqual(at, "/test")
        self.assertIn("It runs.", body)
        self.assertIn("http-equiv=refresh", body)
        self.wait_for(lambda: "It runs." not in self.get("/test"))
        body = self.get("/test")
        self.assertIn(poor.uid.hex()[-4:].upper(), body)
        sent = poor.test[1]                               # every frame came to it
        self.assertGreater(sent, 50)
        self.assertEqual(poor.test[2], sent // 10)
        self.assertIn(f"<td>{sent}</td><td>{sent}</td><td>{sent // 10}</td><td>{sent}</td>", body)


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
        self.up = os.path.join(self.d.name, "units.json")
        self.way = Simulated(self.mamka).way
        self.link = Link(self.m, *self.way(), up=self.up)
        self.seen = self.link.bring_up()

    def tearDown(self):
        self.d.cleanup()

    def test_a_bring_up_through_mamka(self):
        self.assertEqual(self.link.problems, NO_BOOT)
        self.assertEqual(len(self.seen), 20)
        by_uid = {u.uid.hex(): u for u in self.suit.units}
        for s in self.seen:                     # the unit holds the number the map gave it
            u, e = by_uid[s.uid], self.m.units[s.uid]
            self.assertEqual((u.number, s.line, s.kind, s.ads), (e.number, u.line, u.kind, u.ads))
            if NO_BOOT:
                continue
            self.assertTrue(s.diagnostics["start"].startswith("start=2 reset=pin+bor fw=1.0.0 "))
            self.assertNotIn(" end=", s.diagnostics["start"])               # this run is not over
            self.assertTrue(s.diagnostics["the run before"].startswith("start=1 reset=pin+bor "))
            self.assertTrue(s.diagnostics["the run before"].endswith(" took=160ms end=unknown"))
        if not NO_BOOT:                         # Mamka's own two, from her chip 0x05
            self.assertEqual(self.link.mamka["start"], "start=2 reset=pin+bor fw=1.0.0 "
                             "image=confirmed cell=13200mV steps=clock:1,lines:-,phy:1,bms:17 "
                             "took=20ms")
            self.assertTrue(self.link.mamka["the run before"].endswith(
                " end=command units=20 tasks=0 ran=5400s"))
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
        self.assertEqual((self.link.problems, len(self.m.present)), (NO_BOOT, 19))
        for u in self.mamka.units:
            self.assertEqual(u.number, before[u.uid.hex()])
        q = self.m.questions()[0]
        hands = Hands(self.m, self.way)
        hands.blink(q.uid)
        unit = next(u for u in self.mamka.units if u.uid.hex() == q.uid)
        self.assertEqual(unit.regs[(stp.CHIP_UNIT, stp.REG_LED)], 1)
        hands.blink(None)
        self.assertEqual(unit.regs[(stp.CHIP_UNIT, stp.REG_LED)], 0)

    def test_the_listener_finishes_what_another_asked_for(self):
        units, order = read_up(self.up)
        self.assertEqual((len(units), order), (20, self.link.order))
        send, _ = self.way()                              # Storož, say, with the suit on again
        send(stp.frames_datagram([stp.power(stp.POWER_ON)]))
        self.link.receive, receive = lambda: [], self.link.receive
        for d in receive():
            if stp.parse_datagram(d)[0] == stp.D_FRAMES and any(
                    f[1] == stp.K_DISCOVER | stp.ANSWER
                    for f in stp.parse_frames(stp.parse_datagram(d)[2])):
                break
            self.link.heard(d)                            # event 5 first: nobody is up
        self.assertEqual((self.m.present, os.path.exists(self.up)), ({}, False))
        self.link.receive = receive
        send(stp.frames_datagram([stp.power(stp.POWER_ON)]))
        self.link.listen()                                # event 5, *discover* and event 3
        self.assertEqual((self.link.problems, len(self.m.present)), (NO_BOOT, 20))
        self.assertEqual(len(read_up(self.up)[0]), 20)
        send(stp.frames_datagram([stp.power(stp.POWER_OFF)]))
        self.link.listen()                                # off in order: nobody, and no *discover*
        self.assertEqual((self.m.present, self.link.due), ({}, None))
        self.assertIsNone(read_up(self.up))

    def test_no_event_3_is_said_and_the_rest_done(self):
        self.link.patience = 0.0
        found = [u for u in self.mamka.start() if stp.parse_frames(stp.parse_datagram(u)[2])]
        for d in found:
            frames = [f for f in stp.parse_frames(stp.parse_datagram(d)[2])
                      if stp.parse_event(f) is None]      # her event 3 lost
            self.link.heard(stp.frames_datagram(frames))
        self.link.listen()
        self.assertEqual(self.link.problems[0], "no event 3: the discover's end did not come")
        self.assertEqual(self.m.problems, self.link.problems)
        self.assertEqual(len(self.m.present), 20)

    def test_the_lines_down_while_it_reads(self):
        send, exchange = self.way()[0], self.link.exchange
        os.unlink(self.up)

        def cut(frames):                                  # as the tables are read, the lines go
            if frames and frames[0][1] == stp.K_READ:
                self.link.exchange = exchange
                self.link.heard(stp.frames_datagram([stp.event(stp.EV_POWER, stp.POWER_AGAIN, 0)]))
            return exchange(frames)
        send(stp.frames_datagram([stp.power(stp.POWER_AGAIN)]))
        self.link.exchange = cut
        self.link.listen()
        self.assertEqual((self.m.present, os.path.exists(self.up)), ({}, False))

    def test_the_map_started_again_while_the_suit_runs(self):
        numbers = {u.uid: u.number for u in self.mamka.units}
        gone = self.mamka.units.pop(3)
        with open(self.up) as f:
            before = f.read()
        again = Map(self.m.path)
        link = Link(again, *self.way(), up=self.up)
        link.restore()
        self.assertEqual(sorted(again.present), sorted(u.uid.hex() for u in self.mamka.units))
        self.assertEqual(again.problems, [f"{gone.uid.hex()[-4:].upper()}: no answer to the "
                                          "table's read"])
        self.assertEqual({u.uid: u.number for u in self.mamka.units},
                         {k: v for k, v in numbers.items() if k != gone.uid})
        with open(self.up) as f:
            self.assertEqual(f.read(), before)            # untouched: the reader goes on
        self.assertEqual(len(link.order), 19)

    def test_the_diagnostics_and_measuring_from_her_cycles(self):
        self.mamka.measuring = True
        head = self.suit.unit("head")
        for i in range(64):
            for d in self.mamka.tick():
                self.link.heard(d)
        self.assertEqual(self.m.mode, "measuring")
        shown = next(r for r in self.m.table() if r["uid"] == head.uid.hex())["diagnostics"]
        self.assertEqual((shown["electrodes off"], shown["temperature"], shown["lowest 3.3 V"]),
                         ("none", "32 °C", "3.27 V"))
        frame = stp.Diagnostics(head.number, 95, p_on=0xFFFB, n_on=0xEFFB, low_mv=3400).pack()
        self.m.diagnosed(frame)
        shown = next(r for r in self.m.table() if r["uid"] == head.uid.hex())["diagnostics"]
        self.assertEqual((shown["electrodes off"], shown["lowest 3.3 V"]), ("3 13", "3.27 V"))
        self.link.heard(stp.frames_datagram([stp.event(stp.EV_STOPPED, 0, 64)]))
        self.assertEqual(self.m.mode, "stopped")
