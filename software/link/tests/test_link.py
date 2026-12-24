import os
import socket
import sys
import tempfile
import threading
import time
import unittest

import mamkalink                                   # noqa: F401, puts the protocol on the path
from mamkalink import Daemon, Router
from ci import stp
from suitsim import Mamka, Suit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "map"))
from suitmap import Map                             # noqa: E402
from suitmap.link import Link, Local                # noqa: E402


def frames_of(datagrams: list[bytes]) -> list[bytes]:
    return [f for d in datagrams for f in stp.parse_frames(stp.parse_datagram(d)[2])]


class TestRouter(unittest.TestCase):
    def test_two_clients_one_number(self):
        r, a, b = Router(), object(), object()
        down = r.down(a, stp.frames_datagram([stp.read(0x61, 0, 0x40, 25, number=1)]))
        down += r.down(b, stp.frames_datagram([stp.read(0x61, 0, 0x40, 25, number=1)]))
        sent = [stp.Frame.unpack(f) for f in frames_of(down)]
        self.assertNotEqual(sent[0].number, sent[1].number)      # numbered anew
        up = stp.frames_datagram([stp.read_answer(sent[1], bytes(25)),
                                  stp.read_answer(sent[0], bytes(range(25)))])
        to_all, mine = r.up(up)
        self.assertEqual(to_all, [])
        got_a, got_b = frames_of(mine[a]), frames_of(mine[b])
        self.assertEqual([stp.Frame.unpack(f).number for f in got_a + got_b], [1, 1])
        self.assertEqual(stp.Registers.unpack(got_a[0]).values, bytes(range(25)))

    def test_unasked_and_events_go_to_all(self):
        r, a = Router(), object()
        down = r.down(a, stp.frames_datagram([stp.read(stp.MAMKA, 0, 0x02, 1)]))
        n = stp.Frame.unpack(frames_of(down)[0]).number
        ev = stp.event(stp.EV_LINK_BACK, 0, n)          # a cycle whose low byte is the number
        to_all, mine = r.up(stp.frames_datagram([ev]))
        self.assertEqual((frames_of(to_all), mine), ([ev], {}))

    def test_an_event_is_no_answer_to_a_write_of_its_number(self):
        r, a = Router(), object()
        down = r.down(a, stp.frames_datagram([stp.write(stp.MAMKA, 0, stp.REG_FAN, 50)]))
        sent = stp.Frame.unpack(frames_of(down)[0])
        alarm = stp.event(stp.EV_BMS_ALARM, 14, sent.number)     # the write's number, by chance
        to_all, mine = r.up(stp.frames_datagram([alarm, stp.result(sent)]))
        self.assertEqual(frames_of(to_all), [alarm])             # to everyone, Storož among them
        self.assertEqual([f[1] for f in frames_of(mine[a])], [stp.K_WRITE | stp.ANSWER])

    def test_an_answer_in_a_cycle_reaches_its_asker(self):
        r, a = Router(), object()
        down = r.down(a, stp.frames_datagram([stp.write(0x61, 0, stp.REG_LED, 1, number=7)]))
        done = stp.result(stp.Frame.unpack(frames_of(down)[0]))
        cycle = stp.cycle_datagram(100, [None], [stp.DATA2_LEN], [done])
        to_all, mine = r.up(cycle)
        self.assertEqual(to_all, [cycle])                     # the cycle to all, as it came
        answer = stp.Frame.unpack(frames_of(mine[a])[0])
        self.assertEqual((answer.unit, answer.number, answer.body[0]), (0x61, 7, stp.DONE))

    def test_the_bus_test_passes_as_it_came(self):
        r = Router()
        f = stp.bus_test(0x61, 3)
        self.assertEqual(frames_of(r.down(object(), stp.frames_datagram([f]))), [f])
        with self.assertRaises(ValueError):
            r.down(object(), stp.datagram(stp.D_CYCLE, 0, b""))


class TestDaemon(unittest.TestCase):
    """The link on this machine, the simulator's Mamka behind a UDP socket of her own."""

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.her = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.her.bind(("127.0.0.1", 0))
        self.path = os.path.join(self.d.name, "link.sock")
        self.link = Daemon(self.path, "127.0.0.1", 0, "127.0.0.1", self.her.getsockname()[1])
        self.bata = self.link.udp.getsockname()
        self.mamka = Mamka(Suit.standard(4, gloves=False, socks=False).units)
        self.running = threading.Thread(target=self.link.serve)
        self.running.start()
        self.serving = threading.Thread(target=self.serve_her)
        self.serving.start()

    def serve_her(self):
        self.her.settimeout(0.5)
        try:
            while True:
                d, _ = self.her.recvfrom(2048)
                for up in self.mamka.down(d):
                    self.her.sendto(up, self.bata)
        except (TimeoutError, OSError):
            pass

    def tearDown(self):
        self.link.stop()
        self.running.join()
        self.serving.join()
        self.her.close()
        self.d.cleanup()

    def test_the_map_brings_the_suit_up_through_the_link(self):
        watcher = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)   # Storož, say
        watcher.connect(self.path)
        local = Local(self.path)
        m = Map(os.path.join(self.d.name, "map.json"))
        link = Link(m, local.send, local.receive, patience=2)
        try:
            seen = link.bring_up(again=True)
        finally:
            local.close()
        # without NIC-SDK beside the repository the map says so, and reads everything else
        no_boot = [] if stp.bootlog else ["the boot logs not read: NIC-SDK's tools/bootlog.py "
                                          "not found"]
        self.assertEqual((link.problems, len(seen)), (no_boot, 4))
        self.assertTrue(all(u.number for u in self.mamka.units))
        watcher.settimeout(0.5)
        heard = []
        try:
            while True:
                heard += frames_of([watcher.recv(2048)])
        except TimeoutError:
            pass
        watcher.close()
        kinds = {f[1] for f in heard}
        self.assertIn(stp.K_DISCOVER | stp.ANSWER, kinds)        # what she found, to all
        self.assertTrue(any(stp.parse_event(f) for f in heard))  # and event 3
        answers = [f for f in heard if f[1] & stp.ANSWER and f[1] != stp.K_DISCOVER | stp.ANSWER
                   and not stp.parse_event(f)]
        self.assertEqual(answers, [])                            # not the map's answers

    def test_a_client_finds_the_link_again(self):
        local = Local(self.path)
        ask = stp.frames_datagram([stp.read(stp.MAMKA, 0, stp.REG_STATE, 1)])
        self.link.stop()                                         # the link ends, and is back
        self.running.join()
        self.assertEqual(local.receive(), [])
        self.assertFalse(local.up)
        self.link = Daemon(self.path, "127.0.0.1", 0, "127.0.0.1", self.her.getsockname()[1])
        self.bata = self.link.udp.getsockname()
        self.running = threading.Thread(target=self.link.serve)
        self.running.start()
        self.serving.join()                                      # she waits 0.5 s for a word
        self.serving = threading.Thread(target=self.serve_her)
        self.serving.start()
        got, end = [], time.monotonic() + 2.0
        while not got and time.monotonic() < end:
            local.send(ask)
            got = local.receive()
        local.close()
        self.assertEqual(stp.Registers.unpack(frames_of(got)[0]).values, b"\x04")

    def test_a_client_that_does_not_read_holds_nobody(self):
        lazy = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        lazy.connect(self.path)
        busy = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        busy.connect(self.path)
        busy.settimeout(1)
        while len(self.link.clients) < 2:   # the link has taken both in before anything is sent
            time.sleep(0.01)
        cycle = stp.cycle_datagram(1, [None] * 20, [stp.DATA2_LEN] * 20)
        got = 0
        try:
            for _ in range(60):                 # a second's worth, ten at a time
                for _ in range(10):
                    self.her.sendto(cycle, self.bata)
                for _ in range(10):
                    busy.recv(2048)
                    got += 1
        except TimeoutError:
            pass
        self.assertEqual(got, 600)
        self.assertGreater(sum(self.link.dropped.values()), 0)
        lazy.close()
        busy.close()


if __name__ == "__main__":
    unittest.main()
