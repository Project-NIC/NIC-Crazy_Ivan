"""The map's page: plain HTTP and HTML forms, no JavaScript (bata/SOFTWARE.md, *The map*). The page
itself reloads every 2 s: Storož's state, shown with no button, resuming staying over SSH, the
lines' pieces, what the last bring-up found wrong, the questions, then a table by line, the
settings only while nothing is measured, and the bring-up again. What takes a choice, a line's
piece or a unit's place, stands on a page of its own that does not reload, so nothing chosen is
lost, the value of now chosen first; the bus test on a third.
"""
from __future__ import annotations

import html
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from ci import stp

from .core import Map
from .link import Hands
from .lists import PIECE_NAMES, PLACES

STYLE = ("body{font-family:sans-serif;margin:1em}table{border-collapse:collapse}"
         "td,th{border:1px solid #888;padding:.2em .5em}.missing,.wrong{color:#a00}"
         ".ask{background:#ffd}form{display:inline;margin:0}")
TEST_S = 600                        # s, the longest bus test asked at once
e = html.escape


def _head(title: str, reload: bool) -> str:
    return ("<!doctype html><meta charset=utf-8>"
            + ("<meta http-equiv=refresh content=2>" if reload else "")
            + f"<title>{e(title)}</title><style>{STYLE}</style><h1>{e(title)}</h1>")


def _button(path: str, text: str, **hidden) -> str:
    """A form of one button."""
    fields = "".join(f"<input type=hidden name={k} value={e(str(v))}>" for k, v in hidden.items())
    return f"<form method=post action={path}>{fields}<button>{e(text)}</button></form>"


def page(m: Map, storoz: str, hands: Hands | None = None) -> str:
    out = [_head("The suit's map", reload=True),
           f"<p>Storož: {e(storoz)}. Mode: {m.mode}.</p>"]
    if hands is not None:
        ways = [_button("/again", "bring up again: the lines off and on")]
        if m.service:
            ways += [_button("/find", "look for units without a number"),
                     "<a href=/test>the bus test</a>"]
        out.append(f"<p>{len(m.present)} units are up. {' '.join(ways)}</p>")
    out.append("<p>Lines: " + ", ".join(
        f"{n} {e(PIECE_NAMES.get(m.lines.get(n, 0), 'open'))} <a href=/line?line={n}>change</a>"
        for n in sorted(m.lines)) + ".</p>")
    modes = {0: "960 Hz summed", 1: "120 Hz"}
    imu = (modes[m.imu_mode] if m.measuring
           else _button("/suit", modes[m.imu_mode], imu_mode=1 - m.imu_mode))
    out.append(f"<p>The IMUs, the whole suit: {imu}.</p>")
    out += [f"<p class=wrong>{e(p)}</p>" for p in m.problems]
    for q in m.questions():
        out.append(f"<p class=ask>Line {q.line}: which place is the unit "
                   f"{e(q.uid[-4:].upper())}? <a href=/place?uid={e(q.uid)}>choose</a></p>")
    if m.no_bias():
        out.append("<p class=ask>Which module drives the bias? None of those that are up does: "
                   "press the \"no\" in its row, while nothing is measured.</p>")
    out.append("<table><tr><th>line</th><th>place</th><th>UID</th><th>kind</th><th>number</th>"
               "<th>firmware</th><th>state</th><th>bias</th><th>strip's ground</th>"
               "<th>diagnostics</th></tr>")
    for r in m.table():
        uid = r["uid"]
        state = "present" if r["present"] else "missing"
        if r["replaces"]:
            state += f", replaces {e(r['replaces'])} {_button('/confirm', 'confirm', uid=uid)}"
        if m.present and not r["present"]:
            state += " " + _button("/forget", "forget", uid=uid)
        module = r["kind"] == "module"      # the bias is a module's alone
        bias, shield = "yes" if r["bias"] else "no", "driven" if r["shield"] else "ground"
        if not m.measuring:
            bias = _button("/set", bias, uid=uid, bias=0 if r["bias"] else 1)
            shield = _button("/set", shield, uid=uid, shield=0 if r["shield"] else 1)
        diag = ", ".join(f"{e(str(k))}: {e(str(v))}" for k, v in r["diagnostics"].items())
        again = " " + _button("/unplace", "place again", uid=uid) if r["place"] else ""
        cells = [r["line"], f"{r['place'] or ''} {e(r['place_name'])}{again}",
                 e(r["uid4"]) + (" (blinking)" if r["blinking"] else ""), e(r["kind"]),
                 f"{r['number']:#04x}", r["firmware"] or "", state,
                 bias if r["sensing"] and module else "", shield if r["sensing"] else "", diag]
        out.append(("<tr>" if r["present"] else "<tr class=missing>")
                   + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
    out.append("</table>")
    return "".join(out)


def line_page(m: Map, line: int) -> str:
    """The piece a line carries, the one it has now chosen first."""
    now = m.lines[line]
    options = "".join(f"<option value={k}{' selected' if k == now else ''}>{k} {e(v)}</option>"
                      for k, v in {0: "open", **PIECE_NAMES}.items())
    return (_head(f"Line {line}", reload=False)
            + f"<p>It carries <form method=post action=/line><input type=hidden name=line "
              f"value={line}><select name=piece>{options}</select> <button>set</button></form></p>"
              "<p><a href=/>back</a></p>")


def place_page(m: Map, uid: str) -> str:
    """The place of a unit asked about, from the free places of its line's piece."""
    q = m.units[uid]
    places = "".join(f"<option value={p}>{p} {e(PLACES[p])}</option>"
                     for p in m.free_places(q.line))
    blink = ("its LED blinks" if m.blinking == uid
             else _button("/ask", "blink its LED", uid=uid))
    choose = (f"<form method=post action=/answer><input type=hidden name=uid value={e(uid)}>"
              f"<select name=place>{places}</select> <button>this place</button></form>" if places
              else "no place of the line is free: forget a missing unit first")
    return (_head(f"Line {q.line}: which place is the unit {uid[-4:].upper()}?", reload=False)
            + f"<p>{blink}</p><p>{choose}</p><p><a href=/>back</a></p>")


def test_page(m: Map, hands: Hands) -> str:
    """The bus test: its time and its button, or, while it runs, its counts so far."""
    out = [_head("The bus test", reload=hands.testing)]
    if hands.testing:
        out.append(f"<p>It runs. {_button('/test-stop', 'stop')}</p>")
    elif m.service:
        out.append("<p><form method=post action=/test>Every unit that is up, for <input "
                   f"name=seconds type=number min=1 max={TEST_S} value=10> s <button>begin"
                   "</button></form></p>")
    else:
        out.append("<p>Only in the service mode.</p>")
    if hands.test:
        out.append("<table><tr><th>line</th><th>UID</th><th>kind</th><th>sent</th>"
                   "<th>received by it</th><th>bytes in error</th><th>came back</th></tr>")
        for r in sorted(hands.test.values(), key=lambda r: (r["line"], r["unit"])):
            out.append("<tr>" + "".join(f"<td>{e(str(r[k]))}</td>" for k in (
                "line", "unit", "kind", "sent", "received", "wrong", "back")) + "</tr>")
        out.append("</table>")
    out.append("<p><a href=/>back</a></p>")
    return "".join(out)


def serve(m: Map, host: str = "127.0.0.1", port: int = 8080,
          storoz: Callable[[], str] = lambda: "unknown",
          hands: Hands | None = None) -> ThreadingHTTPServer:
    """The page on host:port, Baťa's local network's address, never a public one. `hands` does
    what is asked of the suit itself, the LED, the bring-up again and the bus test."""

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):                      # quiet
            pass

        def _html(self, body: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body.encode())))
            self.end_headers()
            self.wfile.write(body.encode())

        def do_GET(self):
            at = urlsplit(self.path)
            asked = {k: v[0] for k, v in parse_qs(at.query).items()}
            with m.lock:
                if at.path == "/":
                    body = page(m, storoz(), hands)
                elif at.path == "/line" and asked.get("line") in {str(n) for n in m.lines}:
                    body = line_page(m, int(asked["line"]))
                elif at.path == "/place" and asked.get("uid") in m.units:
                    body = place_page(m, asked["uid"])
                elif at.path == "/test" and hands is not None:
                    body = test_page(m, hands)
                else:
                    body = ""
            if body:
                self._html(body)
            else:
                self.send_error(404)

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            form = {k: v[0] for k, v in parse_qs(self.rfile.read(n).decode()).items()}
            try:
                then = self._suit(form) or self._unit(form.get("uid", ""), form)
            except (ValueError, KeyError, PermissionError) as exc:
                self.send_error(400, str(exc))
                return
            if then is None:
                self.send_error(404)
                return
            self.send_response(303)
            self.send_header("Location", then)
            self.end_headers()

        def _suit(self, form: dict) -> str | None:
            """What is asked of the whole suit; where the browser goes after it."""
            if self.path == "/line":
                with m.lock:
                    m.set_piece(int(form["line"]), int(form["piece"]))
                return "/"
            if self.path == "/suit":
                with m.lock:
                    m.set_suit(imu_mode=int(form["imu_mode"]))
                return "/"
            if hands is None:
                return None
            if self.path in ("/again", "/find"):
                hands.power(stp.POWER_AGAIN if self.path == "/again" else stp.POWER_DISCOVER)
                return "/"
            if self.path == "/test":
                hands.test_start(min(TEST_S, max(1, int(form["seconds"]))))
                return "/test"
            if self.path == "/test-stop":
                hands.test_stop()
                return "/test"
            return None

        def _unit(self, uid: str, form: dict) -> str | None:
            """What is asked of one unit; where the browser goes after it."""
            ways = {"/unplace": m.unplace, "/confirm": m.confirm, "/forget": m.forget}
            if self.path not in (*ways, "/answer", "/ask", "/set"):
                return None
            with m.lock:
                if uid not in m.units:
                    raise ValueError("no such unit")
                if self.path in ways:
                    ways[self.path](uid)
                elif self.path == "/answer":
                    m.answer(uid, int(form["place"]))
                elif self.path == "/ask":
                    m.ask(uid)
                else:
                    m.set(uid, bias=bool(int(form["bias"])) if "bias" in form else None,
                          shield=int(form["shield"]) if "shield" in form else None)
            if self.path in ("/answer", "/ask") and hands is not None:
                hands.blink(uid if self.path == "/ask" else None)
            return f"/place?uid={uid}" if self.path == "/ask" else "/"

    return ThreadingHTTPServer((host, port), Handler)
