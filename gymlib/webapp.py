"""Local web GUI for the gym: python gym.py gui

A small standard-library HTTP server that serves one page (gymlib/web/) and a JSON API on top of
gymlib.service. It executes your code, so it is locked down:

* it listens on 127.0.0.1 only;
* requests whose Host header is not 127.0.0.1:<port> / localhost:<port> are refused (DNS rebinding);
* every API call needs the per-session token embedded in the page, so other websites open in your
  browser cannot drive it (they can neither read the page nor send the custom header).
"""

from __future__ import annotations

import math
import json
import secrets
import threading
import webbrowser
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from gymlib import mine
from gymlib import service as svc
from gymlib import state as st
from gymlib.loader import ROOT

WEB = Path(__file__).resolve().parent / "web"
STATIC = {"/app.js": "text/javascript", "/learn.js": "text/javascript", "/mine.js": "text/javascript", "/style.css": "text/css"}
ICONS = {"/favicon.svg": "image/svg+xml", "/favicon.ico": "image/x-icon"}  # .ico: fallback for browsers without SVG icons
VENDOR = WEB / "vendor"  # CodeMirror, marked and KaTeX, bundled so the GUI works offline (see vendor/README.md)
VENDOR_TYPES = {
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".woff2": "font/woff2",
}
MAX_BODY = 2_000_000
STATE_LOCK = threading.Lock()  # one writer of .gym/state.json at a time (test runs happen outside it)


def _rel(path: Path | None) -> str | None:
    if path is None:
        return None
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _test(ex) -> dict:
    with STATE_LOCK:
        state = st.load()
        if svc.ensure_file(ex, state):
            st.save(state)
        if svc.needs_attempt(ex, state):
            return {"untouched": True}
    run = svc.run_tests(ex)
    result = {
        "untouched": False,
        "ok": run.ok,
        "timed_out": run.timed_out,
        "compile_error": run.compile_error,
        "timeout_s": svc.TEST_TIMEOUT_S,
        "returncode": run.returncode,
        "seconds": round(run.seconds, 2),
        "passed": run.passed,
        "failed": run.failed,
        "cases": [
            {**asdict(c), "message": c.message[:4000], "details": c.details[-8000:]} for c in run.cases
        ],
        "output": run.output[-12000:],
    }
    with STATE_LOCK:
        result["steps"] = svc.record_steps(ex, run)
    if run.ok:
        with STATE_LOCK:
            rec = svc.record_pass(ex)
            line = mine.takeaway(ex, st.load())
        if rec["already"]:
            result["record"] = {"already": True}
        else:
            entry = rec["entry"]
            result["record"] = {
                "already": False,
                "takeaway": line["text"] if line else "",  # what the learner wrote after an earlier pass
                "seconds": entry["seconds"],
                "hints": entry["hints"],
                "solution_seen": entry["solution_seen"],
                "late": entry["late"],
                "mock": entry["mock"],
                "due": rec["due"].isoformat(),
                "target_minutes": ex.minutes,
                "first_pass_minutes": math.ceil(ex.minutes * entry["target_factor"]) if entry.get("target_factor") else None,
            }
    return result


def route(method: str, parts: list[str], body: dict) -> dict:
    """parts = path segments after /api/."""
    if method == "GET" and parts == ["exercises"]:
        return svc.list_exercises()
    if parts == ["language"]:
        if method == "GET":
            return svc.language_view()
        if method == "POST":
            with STATE_LOCK:
                return svc.set_lang(str(body.get("lang") or ""))
    if method == "GET" and parts == ["today"]:
        with STATE_LOCK:  # may record that a lesson was just completed
            return svc.today_plan()
    if method == "GET" and parts == ["progress"]:
        with STATE_LOCK:
            return svc.progress_summary()
    if parts[:1] == ["mock"]:
        if method == "GET" and len(parts) == 1:
            return {"mock": svc.mock_info()}
        if method == "POST" and parts[1:] == ["start"]:
            minutes = body.get("minutes")
            with STATE_LOCK:
                return svc.start_mock(
                    body.get("track") or None,
                    body.get("difficulty") or "medium",
                    int(body.get("n") or 2),
                    max(5, min(int(minutes), 240)) if minutes else None,
                    body.get("lang") or None,
                )
        if method == "POST" and parts[1:] == ["end"]:
            with STATE_LOCK:
                return {"summary": svc.end_mock(bool(body.get("abandon")))}
    if method == "GET" and len(parts) == 2 and parts[0] == "given":  # also in a mock round: it says what is there, not how to solve
        from gymlib import given

        if parts[1] not in given.FILES:
            raise svc.ServiceError("Only C++ and Rust exercises come with a file of the gym")
        return given.view(parts[1])
    if method == "GET" and parts == ["cheatsheets"]:
        return {"sheets": svc.cheatsheets()}
    if method == "POST" and parts == ["cheatsheets", "search"]:
        return {"results": svc.cheatsheet_search(str(body.get("query") or ""), body.get("lang"))}
    if parts[:1] == ["quiz"]:
        if method == "GET" and parts[1:] == ["banks"]:
            return {"banks": svc.quiz_banks()}
        if method == "POST" and parts[1:] == ["next"]:
            exclude = body.get("exclude") or []
            return {"card": svc.quiz_next(body.get("topic") or None, bool(body.get("core")), exclude if isinstance(exclude, list) else [])}
        if method == "POST" and parts[1:] == ["answer"]:
            with STATE_LOCK:
                svc.quiz_answer(str(body.get("key", "")), bool(body.get("ok")))
            return {"saved": True}
        if method == "GET" and len(parts) == 3 and parts[1] == "bank":
            return {"cards": svc.quiz_bank(parts[2])}
    if parts[:1] == ["learn"]:
        from gymlib import learning

        if method == "GET" and len(parts) == 1:
            with STATE_LOCK:
                return learning.course_map()
        if method == "POST" and parts[1:] == ["level"]:
            with STATE_LOCK:
                return learning.set_level(*(None if body.get(k) is None else str(body[k]) for k in ("level", "knows")))
        if parts[1:] == ["plan"]:
            with STATE_LOCK:
                if method == "GET":
                    return learning.plan_view()
                if method == "POST" and body.get("clear"):
                    return learning.plan_clear()
                if method == "POST":
                    return learning.plan_set(body.get("hours"), body.get("weeks"), bool(body.get("deep")), body.get("parts"))
        if method == "POST" and parts[1:] == ["run"]:
            code = body.get("code")
            if not isinstance(code, str):
                raise svc.ServiceError("missing 'code'")
            return learning.run_code(code, str(body.get("lang") or "python"))
        if method == "POST" and parts[1:] == ["review", "start"]:
            with STATE_LOCK:
                return learning.review_start()
        if method == "POST" and parts[1:] == ["review", "finish"]:
            with STATE_LOCK:
                return learning.review_finish()
        if method == "POST" and parts[1:] == ["trace"]:
            return learning.trace_steps(str(body.get("lesson") or ""), str(body.get("key") or ""))
        if method == "POST" and parts[1:] == ["trace", "check"]:
            return learning.trace_check(
                str(body.get("lesson") or ""), str(body.get("key") or ""), body.get("step"),
                str(body.get("answer") or ""), bool(body.get("reveal")),
            )
        if method == "POST" and parts[1:] == ["hand"]:
            return learning.hand_start(str(body.get("lesson") or ""), str(body.get("key") or ""))
        if method == "POST" and parts[1:] == ["hand", "move"]:
            return learning.hand_move(str(body.get("lesson") or ""), str(body.get("key") or ""), body.get("n"), body, lock=STATE_LOCK)
        if method == "GET" and parts[1:2] == ["placement"] and len(parts) <= 3:
            with STATE_LOCK:
                return learning.placement_view(part=parts[2] if len(parts) == 3 else None)
        if method == "POST" and parts[1:] == ["placement", "start"]:
            with STATE_LOCK:
                return learning.placement_start(body.get("part"))
        if method == "POST" and parts[1:] == ["placement", "answer"]:
            return learning.placement_answer(str(body.get("module") or ""), str(body.get("key") or ""), body, lock=STATE_LOCK)
        if method == "POST" and parts[1:] == ["placement", "finish"]:
            with STATE_LOCK:
                return learning.placement_finish()
        if method == "POST" and parts[1:] == ["placement", "apply"]:
            with STATE_LOCK:
                return learning.placement_apply(body.get("plan") or {}, str(body.get("level") or ""), body.get("part"))
        if method == "POST" and parts[1:] == ["patterns", "start"]:
            with STATE_LOCK:
                return learning.patterns_start()
        if method == "POST" and parts[1:] == ["patterns", "answer"]:
            return learning.pattern_answer(str(body.get("key") or ""), body, lock=STATE_LOCK)
        if method == "POST" and len(parts) == 4 and parts[1] == "lesson":
            lesson_id, action = parts[2], parts[3]
            if action == "open":
                with STATE_LOCK:
                    return learning.open_lesson(lesson_id, body.get("mode"))
            if action == "answer":
                key = body.get("key")
                if not isinstance(key, str):
                    raise svc.ServiceError("missing 'key'")
                return learning.answer(lesson_id, key, body, lock=STATE_LOCK)
            if action == "skip":
                with STATE_LOCK:
                    return learning.set_skipped(lesson_id, bool(body.get("skipped", True)))
    if len(parts) >= 2 and parts[0] == "exercise":
        ex = svc.get(parts[1])
        action = parts[2] if len(parts) > 2 else ""
        if method == "GET" and action == "":
            with STATE_LOCK:
                return svc.exercise_detail(ex)
        if method == "PUT" and action == "code":
            code = body.get("code")
            if not isinstance(code, str):
                raise svc.ServiceError("missing 'code'")
            with STATE_LOCK:
                return {"hash": svc.save_code(ex, code, body.get("base"), bool(body.get("force")))}
        if method == "POST" and action == "start":
            with STATE_LOCK:
                info = svc.start(ex, fresh=bool(body.get("fresh")))
            return {"clock": info["clock"], "already_solved": info["already_solved"], "backup": _rel(info["backup"])}
        if method == "POST" and action == "test":
            return _test(ex)
        if method == "POST" and action == "hint":
            with STATE_LOCK:
                revealed, total = svc.reveal_hint(ex)
            return {"hints": revealed, "total": total}
        if method == "POST" and action == "solution":
            with STATE_LOCK:
                return svc.solution_parts(ex)
        if method == "PUT" and action == "notes":
            steps = body.get("steps")
            if not isinstance(steps, list):
                raise svc.ServiceError("missing 'steps'")
            with STATE_LOCK:
                svc.save_notes(ex, steps)
            return {"saved": True}
        if action == "mine":
            with STATE_LOCK:
                if method == "GET":
                    return {"entries": mine.my_code(ex)}
                if method == "POST":
                    return {"code": mine.show_code(ex, str(body.get("key") or ""))}
        if method == "PUT" and action == "takeaway":
            with STATE_LOCK:
                return {"takeaway": mine.set_takeaway(ex, str(body.get("text") or ""))}
        if method == "GET" and action == "guide":
            return {"guides": svc.guides_for(ex)}
        if method == "POST" and action == "try":
            source = body.get("source")
            if not isinstance(source, str):
                raise svc.ServiceError("missing 'source'")
            result = svc.try_code(ex, source)
            result["timeout_s"] = svc.TRY_TIMEOUT_S
            return result
        if method == "POST" and action == "reset":
            with STATE_LOCK:
                backup = svc.reset(ex)
            return {"backup": _rel(backup)}
    raise LookupError(f"no route for {method} /api/{'/'.join(parts)}")


class Handler(BaseHTTPRequestHandler):
    server_version = "training-gym"

    def log_message(self, fmt, *args):  # keep the terminal quiet
        pass

    def _send(self, code: int, body: bytes, ctype: str, cache: bool = False) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "max-age=86400" if cache else "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj) -> None:
        self._send(code, json.dumps(obj).encode(), "application/json; charset=utf-8")

    def _host_ok(self) -> bool:
        return self.headers.get("Host", "") in self.server.allowed_hosts  # type: ignore[attr-defined]

    def do_GET(self) -> None:
        if not self._host_ok():
            return self._json(403, {"error": "forbidden host"})
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            html = (WEB / "index.html").read_text().replace("__GYM_TOKEN__", self.server.token)  # type: ignore[attr-defined]
            return self._send(200, html.encode(), "text/html; charset=utf-8")
        if path in STATIC:
            return self._send(200, (WEB / path.lstrip("/")).read_bytes(), STATIC[path] + "; charset=utf-8")
        if path in ICONS:
            return self._send(200, (WEB / path.lstrip("/")).read_bytes(), ICONS[path], cache=True)
        if path.startswith("/vendor/"):
            target = (VENDOR / path[len("/vendor/"):]).resolve()
            if VENDOR.resolve() in target.parents and target.is_file() and target.suffix in VENDOR_TYPES:
                return self._send(200, target.read_bytes(), VENDOR_TYPES[target.suffix], cache=True)
            return self._json(404, {"error": "not found"})
        if path.startswith("/api/"):
            return self._api("GET", path)
        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        self._write("POST")

    def do_PUT(self) -> None:
        self._write("PUT")

    def _write(self, method: str) -> None:
        if not self._host_ok():
            return self._json(403, {"error": "forbidden host"})
        path = urlparse(self.path).path
        if not path.startswith("/api/"):
            return self._json(404, {"error": "not found"})
        self._api(method, path)

    def _api(self, method: str, path: str) -> None:
        token = self.headers.get("X-Gym-Token", "")
        if not secrets.compare_digest(token, self.server.token):  # type: ignore[attr-defined]
            return self._json(401, {"error": "missing or wrong token (reload the page)"})
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            return self._json(413, {"error": "request too large"})
        try:
            body = json.loads(self.rfile.read(length) or b"{}") if length else {}
            result = route(method, [unquote(x) for x in path.strip("/").split("/")[1:]], body)  # "alg01%40cpp"
        except svc.Conflict as exc:
            return self._json(409, {"error": str(exc)})
        except svc.ServiceError as exc:
            return self._json(400, {"error": str(exc)})
        except LookupError as exc:
            return self._json(404, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001 — report, don't crash the server
            return self._json(500, {"error": f"{type(exc).__name__}: {exc}"})
        self._json(200, result)


def make_server(port: int = 8765, token: str | None = None) -> ThreadingHTTPServer:
    """Bind the first free port from `port` upwards (port 0 = any free port)."""
    last_error: OSError | None = None
    candidates = [0] if port == 0 else range(port, port + 20)
    for p in candidates:
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            break
        except OSError as exc:
            last_error = exc
    else:
        raise OSError(f"no free port from {port}") from last_error
    server.daemon_threads = True
    bound = server.server_address[1]
    server.token = token or secrets.token_urlsafe(24)  # type: ignore[attr-defined]
    server.allowed_hosts = {f"127.0.0.1:{bound}", f"localhost:{bound}"}  # type: ignore[attr-defined]
    return server


def serve(port: int = 8765, open_browser: bool = True, token: str | None = None) -> None:
    server = make_server(port, token)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"training-gym GUI running at {url}  (Ctrl+C to stop)", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")
    finally:
        server.server_close()
