import os
import socket
import tempfile
import threading
import time
import unittest

import storoz                                      # noqa: F401, puts the protocol on the path
from storoz import State, Storoz, Watch, describe
from storoz.core import RUNNING
from mamkalink import Daemon
from ci import stp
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


class TestStart(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.state = os.path.join(self.d.name, "run", "state")
        self.mark = os.path.join(self.d.name, "clean")

    def tearDown(self):
        self.d.cleanup()

    def storoz(self, systemd):
        return Storoz(systemd, self.state, self.mark, link=os.path.join(self.d.name, "none"))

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
        self.s = Storoz(self.sd, self.state, os.path.join(self.d.name, "clean"), path,
                        tick=0.05, silent_s=0.5)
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

    def test_mamka_silent(self):
        time.sleep(0.3)
        self.answering = False
        self.assertTrue(self.wait_for(lambda: State(self.state).read() == 4))


if __name__ == "__main__":
    unittest.main()
