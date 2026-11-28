import unittest

from suitsim import Suit, Bata, run_cycle, summarize
from ci import btp, stp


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
        self.assertEqual([u.sender for u in suit.units].count(1), 16)   # the limbs on the first
        self.assertEqual([u.slot for u in suit.units if u.line == 3], [1, 2, 3, 4])
        self.assertEqual((suit.unit("glove L").slot, suit.unit("sock R").slot), (4, 4))
        self.assertEqual(sum(u.imus for u in suit.units), 44 + 48 + 8)      # the socks' four each
        boots = Suit.standard(16, socks=False)
        self.assertEqual(sum(u.imus for u in boots.units), 44 + 48 + 8)     # the feet on the calves
        self.assertEqual(boots.unit("calf R").chips, 8)
        self.assertEqual(sum(u.imus for u in Suit.standard(16, gloves=False, socks=False, feet=False).units), 44)
        bare = Suit.standard(16, gloves=False, socks=False, bare_hands=True)
        self.assertEqual(sum(u.imus for u in bare.units), 44 + 8 + 8)       # the hands on the forearms
        self.assertEqual(sum(u.place for u in suit.units), 20 * 60)
        self.assertEqual(len(suit.unit("head").frames(0, 0.0, suit.steps)[0]), 60)    # two ADS1298
        self.assertEqual(len(suit.unit("neck and upper back").frames(0, 0.0, suit.steps)[0]), 60)
        g = suit.unit("glove L").frames(0, 0.0, suit.steps)[0]
        self.assertEqual((len(g), g[1]), (60, stp.K_END))                     # an ADS1298 and steps
        self.assertEqual((suit.unit("glove L").chips, suit.unit("sock R").chips), (25, 5))  # ADS + IMUs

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

    def test_a_small_suit(self):
        suit = Suit.standard(4, gloves=False, socks=False, feet=False)
        bata = run(suit, 64)
        self.assertEqual(len(suit.datagrams[0]), 8 + 4 * 60 + stp.EXTRA * 34)   # 60 B a module
        self.assertEqual(bata.cycles, 64)
