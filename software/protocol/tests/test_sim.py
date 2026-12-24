import unittest

import random

from suitsim import Suit, Bata, Mamka, Module, run_cycle, summarize
from ci import btp, stp
from ci.crc import crc16


def run(suit: Suit, cycles: int, at=None) -> Bata:
    bata = Bata(suit.units)
    for i in range(cycles):
        if at:
            at(i, suit)
        run_cycle(suit, bata)
    bata.close()
    return bata


class TestSimulator(unittest.TestCase):
    def test_the_map(self):
        suit = Suit.standard(16)
        self.assertEqual(len(suit.units), 20)                  # 16, 2 gloves, 2 socks
        self.assertEqual(max(u.line for u in suit.units), 7)   # line 8 a reserve
        self.assertEqual(sum(u.line <= 4 for u in suit.units), 16)      # the limbs' lines, full
        self.assertEqual([u.slot for u in suit.units if u.line == 3], [1, 2, 3, 4])
        self.assertEqual((suit.unit("glove L").slot, suit.unit("sock R").slot), (4, 4))
        self.assertEqual(sum(u.imus for u in suit.units), 44 + 48 + 8)      # the socks' four each
        boots = Suit.standard(16, socks=False)
        self.assertEqual(sum(u.imus for u in boots.units), 44 + 48 + 8)     # the feet on the calves
        self.assertEqual(boots.unit("calf R").chips, 8)
        body = Suit.standard(16, gloves=False, socks=False, feet=False)
        self.assertEqual(sum(u.imus for u in body.units), 44)
        bare = Suit.standard(16, gloves=False, socks=False, bare_hands=True)
        self.assertEqual(sum(u.imus for u in bare.units), 44 + 8 + 8)    # the hands on the forearms
        self.assertEqual(sum(u.place for u in suit.units), 20 * 60)
        self.assertEqual(len(suit.unit("head").frames(0, 0.0, suit.steps)[0]), 60)    # two ADS1298
        self.assertEqual(len(suit.unit("neck and upper back").frames(0, 0.0, suit.steps)[0]), 60)
        g = suit.unit("glove L").frames(0, 0.0, suit.steps)[0]
        self.assertEqual((len(g), g[1]), (60, stp.K_END))                     # an ADS1298 and steps
        self.assertEqual((suit.unit("glove L").chips, suit.unit("sock R").chips),
                         (25, 5))                                        # the ADS1298 and the IMUs

    def test_a_quarter_second(self):
        suit = Suit.standard(16)
        left = []

        def before_diagnostics(i, suit):
            if i % 32 == 31:
                left.append(len(suit.queue))
        bata = run(suit, 960, before_diagnostics)
        self.assertEqual(len(suit.datagrams[0]), 1446)                  # one datagram a cycle
        self.assertEqual((bata.cycles, bata.lost, bata.again, bata.empty, bata.out_of_step),
                         (960, 0, 0, 0, 0))
        self.assertEqual(bata.steps, 60 * 100)                          # every IMU, every step
        self.assertEqual(len(bata.diagnostics), 20)                    # every unit's came
        out = summarize(btp.Frame.unpack(f) for f in bata.frames_out)
        self.assertEqual(out["packets"][btp.P_SNAPSHOT], 60)           # 960 / 16
        self.assertEqual(out["packets"][btp.P_ECG], 60)
        self.assertEqual(set(left), {0})                               # the seven places keep up

    def test_bad_frames_leave_gaps(self):
        suit = Suit.standard(16, bad_frame_rate=0.02)
        bata = run(suit, 400)
        self.assertGreater(suit.stats["bad"], 0)
        self.assertGreater(bata.empty, 0)
        self.assertLessEqual(bata.empty, suit.stats["bad"])            # no repeat for frames
        self.assertEqual((bata.lost, bata.out_of_step), (0, 0))
        self.assertLess(bata.steps, 25 * 108)

    def test_a_lost_datagram_comes_again(self):
        suit = Suit.standard(16, lost_rate=0.02)
        bata = run(suit, 400)
        self.assertGreater(suit.stats["lost"], 0)
        self.assertEqual(bata.again, suit.stats["lost"])               # each asked for and sent
        self.assertEqual((bata.cycles, bata.lost, bata.empty), (400, 0, 0))

    def test_a_cycle_gone_from_the_ring_is_lost(self):
        def flush(i, suit):
            if i == 101:
                suit.ring.clear()                                      # as if it had overflowed
        suit = Suit.standard(4, gloves=False, socks=False, feet=False)
        send = suit.cycle

        def lossy():
            n = suit.cycle_no
            d = send()
            return None if n == 100 else d
        suit.cycle = lossy
        bata = run(suit, 200, flush)
        self.assertEqual((bata.cycles, bata.lost), (199, 1))

    def test_the_heartbeat_brings_a_unit_back_in_step(self):
        suit = Suit.standard(4, gloves=False, socks=False, feet=False)
        suit.units[2].slip = 1                                         # one cycle ahead
        bata = run(suit, stp.ADS_SPS + stp.PERIOD)
        self.assertEqual(bata.out_of_step, stp.ADS_SPS)                # until the heartbeat
        self.assertEqual(suit.units[2].slip, 0)
        told = [n for n, d in bata.diagnostics.items() if not d.flags & stp.F_FRAMES]
        self.assertEqual(told, [suit.units[2].number])                 # and it says so once

    def test_the_tilt_is_the_turns_summed(self):
        import math
        import struct
        from suitsim.suit import RAW_RATE, SWING_HZ, imu_steps
        for imu in (0, 7):
            turned, before, most = 0.0, None, 0.0
            for k in range(121):                                       # a second of steps
                steps = imu_steps(2 * math.pi * SWING_HZ * k / 120, 8)
                gx, _, _, ax, ay, az = struct.unpack("<6h", steps[imu])
                rate, tilt = gx / RAW_RATE, math.degrees(math.atan2(ay, az))
                turned += (rate + before) / 2 / 120 if before is not None else 0
                before, most = rate, max(most, tilt)
                self.assertAlmostEqual(tilt, turned, delta=0.1)        # °
                self.assertEqual(ax, 0)
            self.assertGreater(most, 10)

    def test_the_places_on_the_body(self):
        for suit in (Suit.standard(16), Suit.standard(4, gloves=False, socks=False)):
            bata = Bata(suit.units)
            units, _ = btp.parse_meta_suit(bata.meta_packet(1).data)
            self.assertEqual([btp.place_line(m.place) for m in units], [u.line for u in suit.units])
        named = {u.name: m.place for u, m in zip(suit.units, units)}
        self.assertEqual(named, {"upper arm L": 2, "forearm L": 3, "upper arm R": 6,
                                 "forearm R": 7})

    def test_the_frames_a_second(self):
        for rate, snapshots, ecg_apart, meta in (
                (btp.RATE_256, 60, 60, 4), (btp.RATE_128, 60, 0, 4), (btp.RATE_64, 30, 0, 2)):
            suit = Suit.standard(16, gloves=False, socks=False)
            bata = Bata(suit.units, rate=rate)
            for _ in range(960):                                       # half a second
                run_cycle(suit, bata)
            self.assertEqual(len(bata.frames_out), snapshots + ecg_apart + meta)

    def test_a_small_suit(self):
        suit = Suit.standard(4, gloves=False, socks=False, feet=False)
        bata = run(suit, 64)
        self.assertEqual(len(suit.datagrams[0]), 8 + 4 * 60 + stp.EXTRA * 34)   # 60 B a module
        self.assertEqual(bata.cycles, 64)


def frames_of(datagrams: list[bytes]) -> list[bytes]:
    return [f for d in datagrams for f in stp.parse_frames(stp.parse_datagram(d)[2])]


class TestMamkaBringUp(unittest.TestCase):
    def setUp(self):
        self.suit = Suit.standard(16)
        self.mamka = Mamka(self.suit.units)

    def test_discover_finds_every_unit_with_its_line_and_kind(self):
        up = frames_of(self.mamka.start())
        answers = [stp.parse_discover_answer(f) for f in up[:-1]]
        self.assertEqual(sorted((uid, line, kind) for uid, line, kind in answers),
                         sorted((u.uid, u.line, u.kind) for u in self.suit.units))
        self.assertEqual(stp.parse_event(up[-1]), (stp.EV_FOUND, 20, 0))
        self.assertTrue(all(u.number == 0 for u in self.suit.units))

    def test_assign_gets_a_slot_on_its_line_and_the_table_reads(self):
        self.mamka.start()
        numbers = {u.uid: stp.address(stp.T_GLOVE if u.kind == stp.KIND_END else stp.T_TWO, i + 1)
                   for i, u in enumerate(self.suit.units)}
        down = stp.frames_datagrams([stp.assign(uid, n, number=i + 1)
                                     for i, (uid, n) in enumerate(numbers.items())])
        up = frames_of([d for x in down for d in self.mamka.down(x)])
        got = [stp.parse_assign_answer(f) for f in up]
        self.assertEqual(sorted(n for n, _, _ in got), sorted(numbers.values()))
        self.assertTrue(all(code == stp.DONE for _, code, _ in got))
        for line in range(1, 8):                # 1-4 on every line, each slot once
            slots = sorted(u.slot for u in self.suit.units if u.line == line)
            self.assertEqual(slots, list(range(1, len(slots) + 1)))
        glove = self.suit.unit("glove L")
        down = stp.frames_datagrams([stp.read(glove.number, stp.CHIP_UNIT, stp.REG_TABLE, 25),
                                     stp.read(glove.number, stp.CHIP_UNIT, 0x40 + 25, 20)])
        r = [stp.Registers.unpack(f).values for f in frames_of(self.mamka.down(down[0]))]
        table = stp.UnitTable.unpack(b"".join(r)[:r[0][0]])
        self.assertEqual((table.uid, table.kind, len(table.chips)), (glove.uid, stp.KIND_END, 25))
        again = stp.frames_datagrams([stp.write(stp.MAMKA, stp.CHIP_UNIT, stp.REG_POWER, 3)])
        up = frames_of(self.mamka.down(again[0]))
        self.assertEqual(stp.parse_event(up[-1])[:2], (stp.EV_FOUND, 20))   # all found again
        self.assertTrue(all(u.number == 0 for u in self.suit.units))

    def bring_up(self) -> None:
        self.mamka.start()
        for i, u in enumerate(self.suit.units):
            n = stp.address(stp.T_GLOVE if u.kind == stp.KIND_END else stp.T_TWO, i + 1)
            self.say(stp.assign(u.uid, n))

    def say(self, *frames: bytes) -> list[bytes]:
        down = stp.frames_datagrams(list(frames))
        return frames_of([d for x in down for d in self.mamka.down(x)])

    def test_an_answer_lost_in_the_first_round_comes_in_the_second(self):
        arrive, lost = self.mamka.suit.arrive, []

        def first_lost(frame):
            if not lost:
                lost.append(frame)
                return None
            return arrive(frame)
        self.mamka.suit.arrive = first_lost
        up = frames_of(self.mamka.start())
        self.assertEqual(stp.parse_event(up[-1]), (stp.EV_FOUND, 20, 0))
        self.assertEqual(len({stp.parse_discover_answer(f)[0] for f in up[:-1]}), 20)
        self.assertEqual(len(up), 21)                                  # each UID passed up once

    def test_discover_alone_finds_who_lost_its_number(self):
        self.bring_up()
        back = self.suit.unit("calf L")
        number, slot = back.number, back.slot
        back.restart()                                                 # as on a new firmware
        up = self.say(stp.power(stp.POWER_DISCOVER))
        self.assertEqual(stp.Frame.unpack(up[0]).body[0], stp.DONE)
        self.assertEqual(stp.parse_discover_answer(up[1]), (back.uid, 3, stp.KIND_EMG))
        self.assertEqual(stp.parse_event(up[-1]), (stp.EV_FOUND, 1, 0))      # no event 5, no other
        self.assertEqual(len(up), 3)
        self.assertEqual(sum(u.number != 0 for u in self.suit.units), 19)    # nobody powered off
        got = stp.parse_assign_answer(self.say(stp.assign(back.uid, number))[0])
        self.assertEqual(got, (number, stp.DONE, slot))                      # its slot again
        self.say(stp.start(0))
        up = self.say(stp.power(stp.POWER_DISCOVER))
        self.assertEqual(stp.Frame.unpack(up[0]).body[0], stp.REFUSED)       # the service mode only

    def test_the_bus_test_counts_what_came_damaged(self):
        self.bring_up()
        u = self.suit.unit("head")
        back = self.say(*(stp.bus_test(u.number, n) for n in range(40)))
        self.assertEqual([stp.Frame.unpack(f).number for f in back], list(range(40)))
        read = stp.read(u.number, stp.CHIP_UNIT, stp.REG_BUS_TEST, stp.BUS_TEST_LEN)
        self.assertEqual(stp.Registers.unpack(self.say(read)[0]).values, b"\x28\0\0\0")
        bad = bytearray(stp.bus_test(u.number, 40)); bad[9] ^= 4; bad[30] ^= 0x18
        self.assertEqual(u.hear(bytes(bad)), stp.bus_test(u.number, 40))
        self.assertEqual(stp.Registers.unpack(self.say(read)[0]).values, b"\x29\0\x02\0")
        self.say(stp.bus_test(u.number, 0))                            # a new test: from zero
        self.assertEqual(stp.Registers.unpack(self.say(read)[0]).values, b"\x01\0\0\0")

    def test_a_write_to_everyone_to_a_type_and_to_mamka(self):
        self.bring_up()
        self.assertEqual(self.say(stp.write(stp.EVERY, stp.CHIP_UNIT, stp.REG_CHECK, 1)), [])
        self.assertTrue(all(u.regs[(0, stp.REG_CHECK)] == 1 for u in self.suit.units))
        self.say(stp.write_many(stp.address(stp.T_GLOVE, 0), stp.CHIP_UNIT, stp.REG_IMU_MODE,
                                b"\1"))
        self.assertEqual({u.name[:5] for u in self.suit.units if u.regs.get((0, stp.REG_IMU_MODE))},
                         {"glove", "sock "})
        self.say(stp.write_many(stp.MAMKA, stp.CHIP_UNIT, stp.REG_REASON, bytes([4, 60])))
        self.assertEqual((self.mamka.regs[stp.REG_REASON], self.mamka.regs[stp.REG_FAN]), (4, 60))

    def test_the_diagnostics_say_who_drives_the_bias(self):
        self.bring_up()
        driving = self.suit.unit("lower back")
        self.say(stp.write(driving.number, stp.CHIP_UNIT, stp.REG_BIAS, 1))
        said = [stp.Diagnostics.unpack(u.diagnostics(31), 0) for u in self.suit.units]
        self.assertEqual([d.unit for d in said if d.drives_bias], [driving.number])
        self.assertTrue(all(d.all_well for d in said))

    def test_two_waits_alike_collide_and_both_are_found(self):
        rng, by_crc = random.Random(7), {}
        while True:                             # two UIDs whose CRC-16s, so waits, are the same
            uid = bytes(rng.getrandbits(8) for _ in range(stp.UID_LEN))
            if crc16(uid) in by_crc:
                break
            by_crc[crc16(uid)] = uid
        units = [Module(1, 0, "a", uid=by_crc[crc16(uid)]), Module(1, 0, "b", uid=uid)]
        mamka = Mamka(units)
        up = frames_of(mamka.start())
        self.assertEqual(mamka.collisions, 2)                          # once in each round
        self.assertEqual(sorted(stp.parse_discover_answer(f)[0] for f in up[:-1]),
                         sorted(u.uid for u in units))
