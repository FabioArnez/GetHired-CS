"""Drive an installed Chrome (or Chromium, Edge, Brave) without a window, with the standard library only.

Chrome speaks its DevTools protocol over two pipes when it is started with --remote-debugging-pipe: JSON messages
that end in a zero byte, read from file descriptor 3 and written to 4.  That needs no web socket and no package.
The browser runs with an empty profile in a temporary directory, so nothing of your own browser is read or changed.

    with Browser() as b:
        b.view(1280, 900, scheme="dark")
        b.goto("http://127.0.0.1:8765/#learn/hash1")
        b.wait("document.querySelector('.lesson-body')")
        print(b.js("document.title"))

Set GYM_CHROME to the program to use if it is not found.
"""

from __future__ import annotations

import base64
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
)
NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge")

# Chrome wants the pipes at 3 and 4. A short Python program moves them there and becomes Chrome.
TRAMPOLINE = """
import fcntl, os, sys
r, w = (fcntl.fcntl(int(n), fcntl.F_DUPFD, 10) for n in sys.argv[1:3])
os.dup2(r, 3)
os.dup2(w, 4)
os.execv(sys.argv[3], sys.argv[3:])
"""


def find_chrome() -> str | None:
    """The browser to drive, or None when there is none on this machine."""
    if os.environ.get("GYM_CHROME"):
        return os.environ["GYM_CHROME"]
    return next((p for p in CANDIDATES if Path(p).exists()), None) or next(filter(None, map(shutil.which, NAMES)), None)


class JsError(AssertionError):
    """The page threw an error while running a script of a test."""


class Browser:
    def __init__(self, chrome: str | None = None, timeout: float = 30.0):
        self.timeout = timeout
        self.errors: list[str] = []  # uncaught errors and console.error calls of the page, since the last take_errors
        self._events: list[dict] = []
        self._buffer = b""
        self._n = 0
        self._profile = tempfile.mkdtemp(prefix="gym-chrome-")
        child_r, self._w = os.pipe()
        self._r, child_w = os.pipe()
        self._proc = subprocess.Popen(
            [sys.executable, "-c", TRAMPOLINE, str(child_r), str(child_w), chrome or find_chrome(),
             "--headless=new", "--remote-debugging-pipe", f"--user-data-dir={self._profile}", "--no-first-run",
             "--no-default-browser-check", "--disable-extensions", "--disable-background-networking",
             "--disable-component-update", "--disable-sync", "--mute-audio", "--hide-scrollbars", "about:blank"],
            pass_fds=(child_r, child_w), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        os.close(child_r)
        os.close(child_w)
        self._session = None
        target = self.send("Target.createTarget", url="about:blank")["targetId"]
        self._session = self.send("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
        for domain in ("Page", "Runtime"):
            self.send(f"{domain}.enable")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self) -> None:
        self._proc.terminate()
        try:
            self._proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self._proc.kill()
            self._proc.wait(timeout=10)
        for fd in (self._r, self._w):
            os.close(fd)
        shutil.rmtree(self._profile, ignore_errors=True)

    # ---- the protocol

    def _read(self, deadline: float) -> dict:
        while b"\0" not in self._buffer:
            left = deadline - time.monotonic()
            if left <= 0 or not select.select([self._r], [], [], left)[0]:
                raise TimeoutError("the browser did not answer in time")
            chunk = os.read(self._r, 1 << 16)
            if not chunk:
                raise RuntimeWarning("the browser closed its pipe")
            self._buffer += chunk
        raw, self._buffer = self._buffer.split(b"\0", 1)
        msg = json.loads(raw)
        method, params = msg.get("method"), msg.get("params", {})
        if method == "Runtime.exceptionThrown":
            d = params["exceptionDetails"]
            self.errors.append((d.get("exception") or {}).get("description") or d.get("text", "error"))
        elif method == "Runtime.consoleAPICalled" and params["type"] == "error":
            self.errors.append("console.error: " + " ".join(str(a.get("value", a.get("description"))) for a in params["args"]))
        return msg

    def send(self, method: str, **params) -> dict:
        self._n += 1
        msg = {"id": self._n, "method": method, "params": params}
        if self._session:
            msg["sessionId"] = self._session
        os.write(self._w, json.dumps(msg).encode() + b"\0")
        deadline = time.monotonic() + self.timeout
        while True:
            answer = self._read(deadline)
            if answer.get("id") == self._n:
                if "error" in answer:
                    raise AssertionError(f"{method}: {answer['error'].get('message')}")
                return answer.get("result", {})

    # ---- what a test does

    def view(self, width: int = 1280, height: int = 900, scheme: str = "light", touch: bool = False) -> None:
        """The size of the window and the colour scheme that the page sees."""
        self.send("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=touch)
        self.send("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": scheme}])

    def js(self, code: str):
        """Run an expression in the page (it may be a promise) and return its value."""
        r = self.send("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True, userGesture=True)
        if "exceptionDetails" in r:
            d = r["exceptionDetails"]
            raise JsError((d.get("exception") or {}).get("description") or d.get("text"))
        return r["result"].get("value")

    def wait(self, condition: str, seconds: float = 15.0):
        """Wait until an expression is true in the page, and return its value."""
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            value = self.js(f"Boolean({condition})")
            if value:
                return value
            time.sleep(0.02)
        raise AssertionError(f"never true in the page: {condition}\nerrors: {self.errors}")

    def goto(self, url: str) -> None:
        """Load a page from scratch (also when only the part after # differs)."""
        self.send("Page.navigate", url="about:blank")
        self.wait("location.href === 'about:blank'")
        self.send("Page.navigate", url=url)
        self.wait("location.href !== 'about:blank' && document.readyState === 'complete'")

    def click(self, x: float, y: float) -> None:
        """A real click of the mouse at a point of the window."""
        for kind in ("mouseMoved", "mousePressed", "mouseReleased"):
            button = {} if kind == "mouseMoved" else {"button": "left", "clickCount": 1}
            self.send("Input.dispatchMouseEvent", type=kind, x=x, y=y, **button)

    def take_errors(self) -> list[str]:
        self.js("0")  # collect what is still in the pipe
        found, self.errors = self.errors, []
        return found

    def screenshot(self, path, full: bool = False) -> None:
        shot = self.send("Page.captureScreenshot", format="png", captureBeyondViewport=full)
        Path(path).write_bytes(base64.b64decode(shot["data"]))
