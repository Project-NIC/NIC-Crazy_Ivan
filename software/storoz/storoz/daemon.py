"""Storož's start, his loop, a halt and a resume, through systemd and the Mamka link.

- **The start:** suit.target active, he carries on, started again while the suit runs; else this
  boot's state, if /run holds one; else the mark a clean shutdown left: found, taken and the
  suit let run; missing, halted with reason 10, an unclean start.
- **The suit let run,** at a clean start and at a resume: suit.target isolated and, once the map
  is there to listen, the power's command 6 to Mamka, the suit on, once a second until her event 5
  says it is taken; he alone asks her for it.
- **The loop,** once a second: halted, the reason and the power's command 4 to Mamka
  (chip 0x00, registers 0x11 and 0x10), and with two modules driving the bias every unit's driver
  off; running, the thermal zones read, one at its limit halting, her state asked (register
  0x02), her datagrams watched, a fatal one or their silence halting, and the link's own absence,
  up once and then gone for LINK_S; and, halted or not, the BMS's block asked (her chip 0x04) and
  his state read again, which `storoz halt` and `storoz resume` write; WATCHDOG=1 to systemd at
  every pass.
- **The battery,** halted or not: once low, the wearer told by the one who holds Baťa's port; at
  0 % told again, and OFF_S later, the battery still there, the suit shut down in order: the
  power's command 1 to Mamka, once a second until her event 5 says it is taken.
- **Mamka shutting the suit down,** at the power's command 1, his or another's, or at the pack's
  low voltage: Baťa switched off in order, `systemctl poweroff`, halted or not; Borovičok before
  him, by a unit of his own (`borovicok-off.service`).
- **The subscribers,** while halted: Baťa's port read, each *subscribe* answered, and once a
  second the halted event to each (CI-BTP's event packet, what 8, the reason in which), the
  battery's with it once it is low (what 10, the charge in which); at the resume event 9 once, and
  the port left to the output service.
- **The headband's main button,** while halted for the reasons 8-10: her input device read, and
  a press held 3 s resumes as `storoz resume` does.
- **A halt:** the state written, then `systemctl isolate storoz.target`. **A resume:** the state
  running, `systemctl isolate suit.target`. Both queued with `--no-block`, not waited for: his
  loop pings the watchdog meanwhile, and at boot, a unit the boot waits for, he would wait for
  himself (systemctl(1), `--no-block`). At a resume the daemon, seeing
  the state running, sends Mamka the power's command 5, so no command 4 of his comes after it.
"""
from __future__ import annotations

import os
import select
import socket
import subprocess
import sys
import time
from typing import Callable

from ci import btp, stp
from ci.charge import EMPTY, Charge
from ci.port import Subscribers
from mamkalink import Client, notify

from .buttons import BY_HOLD, Hold
from .core import (CYCLES_S, MARK, OFF_S, REASONS, RUNNING, SILENT_S, STATE, THERMAL, State,
                   Watch, limits, too_hot)

SUIT, HALTED, MAP = "suit.target", "storoz.target", "suit-map.service"
LINK_S = 10.0                     # s without the link, once it was up: it keeps dying


class Systemd:
    """`systemctl`, as a person would type it, the isolate queued and not waited for."""

    def is_active(self, unit: str) -> bool:
        return subprocess.run(["systemctl", "is-active", "--quiet", unit]).returncode == 0

    def isolate(self, unit: str) -> None:
        subprocess.run(["systemctl", "--no-block", "isolate", unit], check=False)

    def poweroff(self) -> None:
        subprocess.run(["systemctl", "--no-block", "poweroff"], check=False)


class Storoz:
    def __init__(self, systemd=None, state: str = STATE, mark: str = MARK,
                 link: str = stp.LINK_SOCKET, tick: float = 1.0, silent_s: float = SILENT_S,
                 cycles_s: float = CYCLES_S, link_s: float = LINK_S, off_s: float = OFF_S,
                 thermal: str = THERMAL, port: socket.socket | None = None,
                 buttons: Hold | None = None,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.systemd = systemd or Systemd()
        self.state = State(state)
        self.mark = mark
        self.link_path = link
        self.tick = tick
        self.clock = clock
        self.times = (silent_s, cycles_s)
        self.charge = Charge()                # the battery's, for as long as he runs
        self.empty: float | None = None       # since when it is at 0 %
        self.off_s = off_s
        self.low: btp.Packet | None = None    # the event that says it is low, once it is
        self.watch = self._watch()
        self.link = Client(link)
        self.link_s = link_s
        self.linked: float | None = None      # the link's last time up, since the last resume
        self.running = False
        self.reason = RUNNING
        self.asking = False           # the suit let run, Mamka not yet asked for it
        self.going = False            # Baťa's shutdown asked for
        self.thermal = thermal
        self.zones: dict[str, tuple[str, int]] = {}
        self.subscribers = Subscribers(port) if port is not None else None
        self.buttons = buttons
        self.sample = 0               # the suit's sample, from her last datagram's cycle
        self.count = 0                # his events' running count, as CI-BTP's event packet has it
        self.told: int | None = None  # the state the subscribers were last told, and its event
        self.state_event: btp.Packet | None = None

    # --- the start, a halt, a resume -------------------------------------------------------------

    def start(self) -> int:
        """The state he starts in: RUNNING or a reason."""
        self.zones = limits(self.thermal)
        kept = self.state.read()
        if self.systemd.is_active(SUIT):
            self.reason = RUNNING
            self.state.write(RUNNING)
        elif kept:
            self.reason = kept
        elif kept == RUNNING or os.path.exists(self.mark):
            if kept is None:
                os.unlink(self.mark)
            self.resume()
        else:
            self.halt(10)
        return self.reason

    def halt(self, reason: int) -> None:
        print(f"halted, reason {reason}: {REASONS.get(reason, 'unknown')}", file=sys.stderr)
        self.reason, self.asking = reason, False
        self.state.write(reason)
        self.systemd.isolate(HALTED)

    def resume(self) -> None:
        """The suit let run: the state running, the suit's target, and Mamka to be asked for the
        suit; at `storoz resume`, another process, the daemon sees the state and asks her, the
        power's command 5 first, so no command 4 of his can come after it."""
        self.reason, self.asking = RUNNING, True
        self.state.write(RUNNING)
        self.systemd.isolate(SUIT)

    # --- the link ---------------------------------------------------------------------------------

    def _watch(self) -> Watch:
        """The watch begun anew, the battery's charge known already."""
        return Watch(self.clock(), *self.times, self.charge)

    def _connect(self) -> None:
        """The link, tried at every pass until it is up; her silence counted from then."""
        if self.link.connect():
            self.watch = self._watch()

    def to_mamka(self, frames: list[bytes]) -> None:
        self._connect()
        self.link.send(frames)

    # --- the loop ---------------------------------------------------------------------------------

    def serve(self) -> None:
        self.start()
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
        kept = self.state.read()
        if kept is not None and kept != self.reason:          # `storoz halt` or `resume`
            if kept == RUNNING:
                self.to_mamka([stp.power(stp.POWER_RUNNING)])
            self.reason, self.asking = kept, kept == RUNNING
            self.watch, self.linked = self._watch(), None
        if self.reason != RUNNING:
            if self._held():
                return
            frames = [stp.write(stp.MAMKA, stp.CHIP_UNIT, stp.REG_REASON, self.reason),
                      stp.power(stp.POWER_HALTED)]
            if self.reason == 11:             # every unit's driver off, the body left to itself
                frames.append(stp.write(stp.EVERY, stp.CHIP_UNIT, stp.REG_BIAS, 0))
            self.to_mamka(frames + self._battery())
            self._tell(btp.E_HALTED, self.reason)
            return
        if self.told not in (None, RUNNING):
            self._tell(btp.E_RUNNING, 0)      # once, and the output service takes the port back
            if self.subscribers is not None:
                self.subscribers.forget()
        if self.buttons is not None:
            self.buttons.close()
        self.told = RUNNING
        hot = too_hot(self.zones)
        if hot:
            print(f"over its limit: {hot}", file=sys.stderr)
            self.halt(5)
            return
        frames = [stp.read(stp.MAMKA, stp.CHIP_UNIT, stp.REG_STATE, 1)] + self._battery()
        if self.asking and self.systemd.is_active(MAP):
            frames.append(stp.power(stp.POWER_ON))
        self.to_mamka(frames)
        if self.link.up:
            self.linked = self.clock()
            r = self.watch.tick(self.clock())
        else:                         # not her silence: systemd starts the link again
            r = 8 if self.linked is not None and self.clock() - self.linked > self.link_s else None
        if r:
            self.halt(r)

    def _battery(self) -> list[bytes]:
        """The BMS's block asked for and, the battery at 0 % for OFF_S, the suit shut down."""
        if self.charge.now != EMPTY:
            self.empty = None
        elif self.empty is None:
            self.empty = self.clock()
        frames = [stp.read(stp.MAMKA, stp.CHIP_BMS, 0, stp.BMS_LEN)]
        if self.empty is not None and not self.going and self.clock() - self.empty >= self.off_s:
            frames.append(stp.power(stp.POWER_OFF))
        return frames

    def _held(self) -> bool:
        """Her main button held for a reason it may clear: the resume and the power's command 5,
        before any command 4 of this pass."""
        if self.buttons is None or self.reason not in BY_HOLD:
            return False
        self.buttons.open()
        if not self.buttons.held(self.clock()):
            return False
        print("resumed by the headband's main button", file=sys.stderr)
        self.resume()
        self.to_mamka([stp.power(stp.POWER_RUNNING)])
        self.watch, self.linked = self._watch(), None
        return True

    def _event(self, what: int, which: int, detail: bytes = b"") -> btp.Packet:
        """An event of his, the next of the running count."""
        self.count = (self.count + 1) & 0xFF
        return btp.event(self.count, what, which, detail)

    def _tell(self, what: int, which: int) -> None:
        """The subscribers told his state, and that the battery is low once it is; a repeat is the
        same event, its count with it."""
        if self.told != self.reason:
            self.told, self.state_event = self.reason, self._event(what, which)
        if self.subscribers is not None:
            events = [self.state_event] + ([self.low] if self.low is not None else [])
            self.subscribers.send(self.sample, events, self.clock())
            self.subscribers.alive(self.sample, self.clock())

    def _listen(self, wait: float) -> None:
        self._connect()
        port = self.subscribers if self.reason != RUNNING else None
        hold = self.buttons if self.buttons is not None and self.buttons.fd is not None else None
        link = self.link if self.link.up else None
        waiting = [s for s in (link, port, hold) if s is not None]
        if not waiting:
            time.sleep(wait)
            return
        ready, _, _ = select.select(waiting, [], [], wait)
        if port is not None and port in ready:
            port.hear(self.clock())
        if hold is not None and hold in ready:
            hold.read(self.clock())
        if link is None or link not in ready:
            return
        for d in self.link.datagrams():
            try:
                self.sample = stp.parse_datagram(d)[1]
            except ValueError:
                pass
            r = self.watch.datagram(d, self.clock())
            for line in self.watch.said:
                print(line, file=sys.stderr)
            self.watch.said.clear()
            if self.watch.low is not None:
                soc, b = self.watch.low
                self.low = self._event(btp.E_BATTERY, soc,
                                       btp.battery_detail(b.pack_mv, b.current_ma))
                self.watch.low = None
            self.asking = self.asking and not self.watch.on
            if self.watch.off and not self.going:
                self.going, self.asking = True, False
                self.systemd.poweroff()
            if r and self.reason == RUNNING:
                self.halt(r)
