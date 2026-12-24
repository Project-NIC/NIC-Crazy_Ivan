import unittest

from ci import stp
from ci.charge import Charge


def battery(soc: int, pack_mv: int = 12800) -> stp.Battery:
    return stp.Battery((3200,) * 4, pack_mv, -1500, (250, 260, 270), 0, soc, 120 * soc)


class TestCharge(unittest.TestCase):
    def told(self, charge: Charge, *socs: int) -> list:
        return [charge.reading(battery(s)) for s in socs]

    def test_each_threshold_once(self):
        c = Charge()
        self.assertEqual(self.told(c, 22, 21, 21, 21), [None] * 4)
        self.assertEqual(self.told(c, 20, 20, 20), [None, None, 20])    # three in a row
        self.assertEqual(self.told(c, 21, 21, 21, 20, 20, 20, 7), [None] * 7)   # once
        self.assertEqual(self.told(c, 0, 0, 0, 0), [None, None, 0, None])
        self.assertEqual(c.now, 0)

    def test_one_wrong_reading(self):
        c = Charge()
        self.assertEqual(self.told(c, 60, 0, 0, 60, 0, 59, 59), [None] * 7)
        self.assertEqual(self.told(c, 20, 0, 20), [None, None, 20])     # and not 0
        self.assertEqual(self.told(c, 0, 0, 1), [None] * 3)
        self.assertEqual(c.now, 1)

    def test_a_start_with_little_left(self):
        self.assertEqual(self.told(Charge(), 12, 12, 12), [None, None, 12])
        self.assertEqual(self.told(Charge(), 0, 0, 0), [None, None, 0])   # told once, the lower

    def test_no_reading_yet(self):
        c = Charge()
        for _ in range(5):                                   # all zeros: she has not read it
            self.assertIsNone(c.reading(battery(0, pack_mv=0)))
        self.assertIsNone(c.now)


if __name__ == "__main__":
    unittest.main()
