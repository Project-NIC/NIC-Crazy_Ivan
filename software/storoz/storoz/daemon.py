"""Storož's start, his loop, a halt and a resume, through systemd and the Mamka link.

- **The start:** suit.target active, he carries on, started again while the suit runs; else this
  boot's state, if /run holds one; else the mark a clean shutdown left: found, taken and the
  suit's target isolated; missing, halted with reason 10, an unclean start.
- **The loop,** once a second: halted, the reason and the power's command 4 to Mamka
  (chip 0x00, registers 0x11 and 0x10); running, the thermal zones read, one at its limit
  halting, her state asked (register 0x02), her datagrams watched, a fatal one or their silence
  halting; and his state read again, which `storoz halt` and `storoz resume` write; WATCHDOG=1
  to systemd at every pass.
- **The subscribers,** while halted: Baťa's port read, each *subscribe* answered, and once a
  second the halted event to each (CI-BTP's event packet, what 8, the reason in which); at the
  resume event 9 once, and the port left to the output service.
- **The headband's main button,** while halted for the reasons 8-10: her input device read, and
  a press held 3 s resumes as `storoz resume` does.
- **A halt:** the state written, then `systemctl isolate storoz.target`. **A resume:** the state
  running, `systemctl isolate suit.target`; the daemon, seeing it, sends Mamka the power's
  command 5, so no command 4 of his comes after it.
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
from mamkalink import notify

from .buttons import BY_HOLD, Hold
from .core import (CYCLES_S, MARK, RUNNING, SILENT_S, STATE, THERMAL, State, Watch, limits,
                   too_hot)
from .subscribers import Subscribers

SUIT, HALTED = "suit.target", "storoz.target"


class Systemd:
    """`systemctl`, as a person would type it."""

    def is_active(self, unit: str) -> bool:
        return subprocess.run(["systemctl", "is-active", "--quiet", unit]).returncode == 0

    def isolate(self, unit: str) -> None:
        subprocess.run(["systemctl", "isolate", unit], check=False)


class Storoz:
    def __init__(self, systemd=None, state: str = STATE, mark: str = MARK,
                 link: str = stp.LINK_SOCKET, tick: float = 1.0, silent_s: float = SILENT_S,
                 cycles_s: float = CYCLES_S, thermal: str = THERMAL,
                 port: socket.socket | None = None, buttons: Hold | None = None,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.systemd = systemd or Systemd()
        self.state = State(state)
        self.mark = mark
        self.link_path = link
        self.tick = tick
        self.clock = clock
        self.times = (silent_s, cycles_s)
        self.watch = Watch(clock(), *self.times)
        self.link: socket.socket | None = None
        self.running = False
        self.reason = RUNNING
        self.thermal = thermal
        self.zones: dict[str, tuple[str, int]] = {}
        self.subscribers = Subscribers(port) if port is not None else None
        self.buttons = buttons
        self.sample = 0               # the suit's sample, from her last datagram's cycle
        self.count = 0                # his events' running count, as CI-BTP's event packet has it
        self.told: int | None = None  # the state the subscribers were last told

    # --- the start, a halt, a resume -------------------------------------------------------------

    def start(self) -> int:
        """The state he starts in: RUNNING or a reason."""
        self.zones = limits(self.thermal)
        if self.systemd.is_active(SUIT):
            self.reason = RUNNING
            self.state.write(RUNNING)
        elif self.state.read() is not None:
            self.reason = self.state.read()
        elif os.path.exists(self.mark):
            os.unlink(self.mark)
            self.reason = RUNNING
            self.state.write(RUNNING)
            self.systemd.isolate(SUIT)
        else:
            self.halt(10)
        return self.reason

    def halt(self, reason: int) -> None:
        print(f"halted, reason {reason}", file=sys.stderr)
        self.reason = reason
        self.state.write(reason)
        self.systemd.isolate(HALTED)

    def resume(self) -> None:
        """The state running and the suit's target; the daemon, seeing it, sends the power's
        command 5, so no command 4 of his can come after it."""
        self.reason = RUNNING
        self.state.write(RUNNING)
        self.systemd.isolate(SUIT)

    # --- the link ---------------------------------------------------------------------------------

    def _connect(self) -> None:
        if self.link is not None:
            return
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            s.connect(self.link_path)
            s.setblocking(False)
            self.link = s
            self.watch = Watch(self.clock(), *self.times)    # her silence counted from here
        except OSError:
            self.link = None          # the link not up yet: tried again at the next pass

    def to_mamka(self, frames: list[bytes]) -> None:
        self._connect()
        if self.link is None:
            return
        try:
            for d in stp.frames_datagrams(frames):
                self.link.send(d)
        except OSError:
            self._lost()

    def _lost(self) -> None:
        if self.link is not None:
            self.link.close()
        self.link = None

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
        self._lost()

    def stop(self) -> None:
        self.running = False

    def one_pass(self) -> None:
        kept = self.state.read()
        if kept is not None and kept != self.reason:          # `storoz halt` or `resume`
            if kept == RUNNING:
                self.to_mamka([stp.power(5)])
            self.reason = kept
            self.watch = Watch(self.clock(), *self.times)
        if self.reason != RUNNING:
            if self._held():
                return
            self.to_mamka([stp.write(stp.MAMKA, stp.CHIP_UNIT, stp.REG_REASON, self.reason),
                           stp.power(4)])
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
        self.to_mamka([stp.read(stp.MAMKA, stp.CHIP_UNIT, stp.REG_STATE, 1)])
        r = self.watch.tick(self.clock()) if self.link is not None else None
        if r:                         # the link down is not her silence: systemd restarts it
            self.halt(r)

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
        self.to_mamka([stp.power(5)])
        self.watch = Watch(self.clock(), *self.times)
        return True

    def _tell(self, what: int, which: int) -> None:
        """The subscribers told, the same count for the repeats of one state."""
        if self.told != self.reason:
            self.count = (self.count + 1) & 0xFF
            self.told = self.reason
        if self.subscribers is not None:
            self.subscribers.tell(self.sample, self.count, what, which, self.clock())

    def _listen(self, wait: float) -> None:
        self._connect()
        port = self.subscribers if self.reason != RUNNING else None
        hold = self.buttons if self.buttons is not None and self.buttons.fd is not None else None
        waiting = [s for s in (self.link, port, hold) if s is not None]
        if not waiting:
            time.sleep(wait)
            return
        ready, _, _ = select.select(waiting, [], [], wait)
        if port is not None and port in ready:
            port.hear(self.clock())
        if hold is not None and hold in ready:
            hold.read(self.clock())
        if self.link is None or self.link not in ready:
            return
        while True:
            try:
                d = self.link.recv(2048)
            except BlockingIOError:
                return
            except OSError:
                d = b""
            if not d:
                self._lost()
                return
            try:
                self.sample = stp.parse_datagram(d)[1]
            except ValueError:
                pass
            r = self.watch.datagram(d, self.clock())
            if r and self.reason == RUNNING:
                self.halt(r)
