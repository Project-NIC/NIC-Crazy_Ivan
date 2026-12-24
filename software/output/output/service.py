"""The output service's first part: while the suit runs it holds Baťa's port, answers every
*subscribe* as Baťa answers it, sends each subscriber the events it asked for, and once a second
an alive frame to each that got nothing else (porjadok/SOFTWARE.md, *CI-BTP*).

- **The events** are Mamka's own, through the link (mamka/SOFTWARE.md, her registers): her 1 and
  2, a button of a simple headband on line 8 pressed and released, as CI-BTP's 1 and 2, the
  button in `which`; her 4, a BMS alarm, as CI-BTP's 3, the alarm's bit in `which` and the pack's
  voltage and current from her chip 0x04 as last read, which he asks for once a second; her 6 and
  7, measuring started and stopped, as CI-BTP's 5 and 6 with the cycle. The frame's sample is
  the event's cycle. Her other events have no CI-BTP event; CI-BTP's 4 and 7 wait for the
  services that know them, and 8 and 9 are Storož's.
- **The battery low** is his own, CI-BTP's 10, from the same block: the charge at one of Baťa's
  two thresholds (`ci/charge.py`), in `which`, with the pack's voltage and current; from then on
  once a second, the same event with its count, so who subscribes later hears it too.
- **A cycle sent again** (kind 2), which another client of the link asked for, is not read: its
  events came once already.
- **An alive frame's sample** is her last cycle's.
- **Not yet:** the snapshots, the meta packets, the ECG and the vitals, from the model and the
  signals.

Where the pages leave a detail to the code: the voltage and the current are 0 before the first
read; the events' count starts with the service.
"""
from __future__ import annotations

import select
import socket
import struct
import time
from typing import Callable

from ci import btp, stp
from ci.charge import Charge
from ci.port import Subscribers
from mamkalink import Client, notify

FROM_MAMKA = {stp.EV_PRESSED: btp.E_PRESSED, stp.EV_RELEASED: btp.E_RELEASED,
              stp.EV_BMS_ALARM: btp.E_BMS, stp.EV_STARTED: btp.E_START, stp.EV_STOPPED: btp.E_STOP}


class Output:
    def __init__(self, port: socket.socket, link: str = stp.LINK_SOCKET, tick: float = 1.0,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.subscribers = Subscribers(port)
        self.link = Client(link)
        self.tick = tick
        self.clock = clock
        self.sample = 0               # her last cycle
        self.count = 0                # the events' running count, as the event packet has it
        self.pack = (0, 0)            # the pack's mV and mA, from her chip 0x04 as last read
        self.charge = Charge()        # its charge, from the same
        self.low: btp.Packet | None = None    # the event that says it is low, once it is
        self.running = False

    def serve(self) -> None:
        notify(b"READY=1")
        self.running = True
        next_pass = self.clock()
        while self.running:
            if self.clock() >= next_pass:
                self.one_pass()
                notify(b"WATCHDOG=1")
                next_pass += self.tick
            self._listen(max(0.0, next_pass - self.clock()))
        self.link.close()

    def stop(self) -> None:
        self.running = False

    def one_pass(self) -> None:
        """Once a second: the BMS's block asked for, the battery low told again, an alive frame
        to each who got nothing."""
        self.link.send([stp.read(stp.MAMKA, stp.CHIP_BMS, 0x00, stp.BMS_LEN)])
        if self.low is not None:
            self.subscribers.send(self.sample, [self.low], self.clock())
        self.subscribers.alive(self.sample, self.clock())

    def datagram(self, d: bytes) -> None:
        """One of hers through the link: the sample, the BMS's block, her events sent on."""
        try:
            kind, cycle, payload = stp.parse_datagram(d)
            if kind == stp.D_AGAIN:
                return
            frames = (stp.parse_frames(payload) if kind == stp.D_FRAMES
                      else stp.cycle_extra(payload))
        except ValueError:
            return
        if kind == stp.D_CYCLE:
            self.sample = cycle
        for f in frames:
            ev = stp.parse_event(f)
            if ev is not None:
                if ev[0] in FROM_MAMKA:
                    self._event(ev[2], FROM_MAMKA[ev[0]], ev[1])
                continue
            try:
                r = stp.Registers.unpack(f)
            except ValueError:
                continue
            if (r.unit, r.chip, r.reg, len(r.values)) == (stp.MAMKA, stp.CHIP_BMS, 0, stp.BMS_LEN):
                self._battery(stp.Battery.unpack(r.values))

    def _battery(self, b: stp.Battery) -> None:
        self.pack = (b.pack_mv, b.current_ma)
        soc = self.charge.reading(b)
        if soc is not None:
            self.low = self._next(btp.E_BATTERY, soc, btp.battery_detail(*self.pack))

    def _event(self, at: int, what: int, which: int) -> None:
        detail = b""
        if what == btp.E_BMS:
            detail = btp.battery_detail(*self.pack)
        elif what in (btp.E_START, btp.E_STOP):
            detail = struct.pack("<I", at & 0xFFFFFFFF)
        self.subscribers.send(at, [self._next(what, which, detail)], self.clock())

    def _next(self, what: int, which: int, detail: bytes) -> btp.Packet:
        """An event, the next of the running count."""
        self.count = (self.count + 1) & 0xFF
        return btp.event(self.count, what, which, detail)

    def _listen(self, wait: float) -> None:
        self.link.connect()
        link = self.link if self.link.up else None
        waiting = [s for s in (self.subscribers, link) if s is not None]
        ready, _, _ = select.select(waiting, [], [], wait)
        if self.subscribers in ready:
            self.subscribers.hear(self.clock())
        if link is not None and link in ready:
            for d in self.link.datagrams():
                self.datagram(d)
