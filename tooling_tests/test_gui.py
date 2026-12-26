"""Integration tests for the web GUI (gymlib/webapp.py) and the service layer behind it.

The server runs as a subprocess inside a throwaway copy of the repo, so your real progress in .gym/ and
your files in exercises/ are never touched.  Run:  .venv/bin/python -m pytest tooling_tests -q
"""

from __future__ import annotations

import http.client
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ALG01 = "01_algorithms/01_arrays_hashing/alg01_two_sum.py"
DB01 = "08_debugging/db01_classifier_wont_learn.py"
TOKEN = "test-token"


@pytest.fixture(scope="module")
def gym(tmp_path_factory):
    root = tmp_path_factory.mktemp("gym")
    shutil.copy2(REPO / "gym.py", root / "gym.py")
    shutil.copy2(REPO / "pyproject.toml", root / "pyproject.toml")
    shutil.copytree(REPO / "gymlib", root / "gymlib", ignore=shutil.ignore_patterns("__pycache__"))
    (root / "tests").mkdir()
    shutil.copy2(REPO / "tests" / "conftest.py", root / "tests" / "conftest.py")
    for rel in (ALG01, DB01):
        test_rel = Path(rel).with_name("test_" + Path(rel).name)
        for src, dst in ((REPO / "solutions" / rel, root / "solutions" / rel), (REPO / "tests" / test_rel, root / "tests" / test_rel)):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    for guide in ("01_algorithms/README.md", "01_algorithms/01_arrays_hashing/README.md"):
        (root / "exercises" / guide).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / "exercises" / guide, root / "exercises" / guide)
    shutil.copytree(REPO / "theory", root / "theory")
    shutil.copytree(REPO / "cheatsheets", root / "cheatsheets")
    env = dict(os.environ, GYM_TEST_TIMEOUT="5", GYM_TRY_TIMEOUT="3")
    proc = subprocess.Popen(
        [sys.executable, "gym.py", "gui", "--no-browser", "--port", "0", "--token", TOKEN],
        cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    line = proc.stdout.readline()
    assert "running at http://127.0.0.1:" in line, line
    port = int(line.split("127.0.0.1:")[1].split("/")[0])
    yield {"root": root, "port": port}
    proc.terminate()
    proc.wait(timeout=10)


def call(gym, method, path, body=None, token=TOKEN, host=None):
    conn = http.client.HTTPConnection("127.0.0.1", gym["port"], timeout=120)
    headers = {"Content-Type": "application/json"}
    if token:
        headers["X-Gym-Token"] = token
    if host:
        headers["Host"] = host
    conn.request(method, path, body=None if body is None else json.dumps(body), headers=headers)
    res = conn.getresponse()
    raw = res.read()
    conn.close()
    if res.getheader("Content-Type", "").startswith("application/json"):
        return res.status, json.loads(raw)
    return res.status, raw.decode()


def test_security(gym):
    assert call(gym, "GET", "/api/exercises", token=None)[0] == 401
    assert call(gym, "GET", "/api/exercises", token="wrong")[0] == 401
    assert call(gym, "GET", "/api/exercises", host="evil.example:80")[0] == 403
    assert call(gym, "GET", "/", host="evil.example")[0] == 403
    status, html = call(gym, "GET", "/", token=None)
    assert status == 200 and TOKEN in html and "__GYM_TOKEN__" not in html
    assert call(gym, "GET", "/../gym.py", token=None)[0] == 404
    assert call(gym, "POST", "/api/exercise/zz99/test")[0] == 400


def test_offline_bundle(gym):
    status, html = call(gym, "GET", "/", token=None)
    assert status == 200 and "cdnjs" not in html and "https://" not in html
    conn = http.client.HTTPConnection("127.0.0.1", gym["port"], timeout=30)
    for path, ctype in (
        ("/vendor/codemirror/codemirror.min.js", "text/javascript"),
        ("/vendor/katex/katex.min.css", "text/css"),
        ("/vendor/katex/fonts/KaTeX_Main-Regular.woff2", "font/woff2"),
    ):
        conn.request("GET", path)
        res = conn.getresponse()
        body = res.read()
        assert res.status == 200 and res.getheader("Content-Type").startswith(ctype) and len(body) > 1000, path
    assert 'href="/favicon.svg"' in html and 'href="/favicon.ico"' in html
    for path, ctype, magic in (("/favicon.svg", "image/svg+xml", b"<svg"), ("/favicon.ico", "image/x-icon", b"\0\0\1\0")):
        conn.request("GET", path)
        res = conn.getresponse()
        body = res.read()
        assert res.status == 200 and res.getheader("Content-Type") == ctype and body.startswith(magic), path
    for path in ("/vendor/../webapp.py", "/vendor/%2e%2e/webapp.py", "/vendor/README.md", "/vendor/katex"):
        conn.request("GET", path)
        res = conn.getresponse()
        res.read()
        assert res.status == 404, path
    conn.close()


def test_learning_flow(gym):
    status, listing = call(gym, "GET", "/api/exercises")
    assert status == 200
    alg01 = next(e for e in listing["exercises"] if e["id"] == "alg01")
    assert alg01["status"] in ("new", "missing")

    status, d = call(gym, "GET", "/api/exercise/alg01")
    assert status == 200 and d["untouched"] and d["hints"] == [] and d["hints_total"] >= 2
    assert "raise NotImplementedError" in d["code"] and "Problem" in d["statement"]
    stub = d["code"]

    assert call(gym, "POST", "/api/exercise/alg01/test")[1] == {"untouched": True}

    solution = (gym["root"] / "solutions" / ALG01).read_text()
    status, saved = call(gym, "PUT", "/api/exercise/alg01/code", {"code": solution, "base": d["hash"]})
    assert status == 200
    assert (gym["root"] / "exercises" / ALG01).read_text() == solution
    assert call(gym, "PUT", "/api/exercise/alg01/code", {"code": "x = 1\n", "base": "stale"})[0] == 409

    assert call(gym, "POST", "/api/exercise/alg01/start", {})[1]["clock"] == "started"
    assert call(gym, "POST", "/api/exercise/alg01/start", {})[1]["clock"] == "running"
    assert len(call(gym, "POST", "/api/exercise/alg01/hint")[1]["hints"]) == 1

    status, run = call(gym, "POST", "/api/exercise/alg01/test")
    assert status == 200 and run["ok"] and run["failed"] == 0 and run["passed"] >= 3
    assert run["record"]["already"] is False and run["record"]["hints"] == 1
    assert call(gym, "POST", "/api/exercise/alg01/test")[1]["record"] == {"already": True}
    assert call(gym, "GET", "/api/exercise/alg01")[1]["status"] in ("solved", "due")

    wrong = stub.replace("raise NotImplementedError", "return [0, 0]")
    status, saved = call(gym, "PUT", "/api/exercise/alg01/code", {"code": wrong, "base": saved["hash"]})
    status, run = call(gym, "POST", "/api/exercise/alg01/test")
    assert status == 200 and not run["ok"] and run["failed"] > 0
    assert any(c["outcome"] == "fail" and c["message"] for c in run["cases"])

    assert "def two_sum" in call(gym, "POST", "/api/exercise/alg01/solution")[1]["reference"]

    status, reset = call(gym, "POST", "/api/exercise/alg01/reset")
    assert status == 200 and reset["backup"].startswith(".gym/attempts/alg01/")
    d = call(gym, "GET", "/api/exercise/alg01")[1]
    assert d["code"] == stub and d["untouched"] and d["elapsed"] is None


def test_today_and_progress(gym):
    status, t = call(gym, "GET", "/api/today")
    assert status == 200 and t["cards"]["target"] == 5
    assert any(x["id"] == "alg01" and x["done"] for x in t["algo"]), t["algo"]  # first pass was today
    status, p = call(gym, "GET", "/api/progress")
    assert status == 200 and p["total"] == 2 and p["solved"] >= 1 and p["streak"] >= 1
    assert len(p["activity"]) == 28 and p["activity"][-1]["passes"] >= 1 and len(p["quiz"]) >= 9


def test_mock_round_locks_and_unlocks(gym):
    start = {"track": "01_algorithms", "difficulty": "any", "n": 1, "minutes": 10}
    status, r = call(gym, "POST", "/api/mock/start", start)
    assert status == 200 and r["mock"]["ids"] == ["alg01"] and r["mock"]["locking"]
    assert call(gym, "POST", "/api/mock/start", start)[0] == 400  # one round at a time
    d = call(gym, "GET", "/api/exercise/alg01")[1]
    assert d["locked"] and d["untouched"] and d["elapsed"] is not None
    for method, action in (("POST", "hint"), ("POST", "solution"), ("GET", "guide")):
        status, err = call(gym, method, f"/api/exercise/alg01/{action}")
        assert status == 400 and "locked" in err["error"], (action, err)
    for method, path, body in (("GET", "/api/cheatsheets", None), ("POST", "/api/cheatsheets/search", {"query": "heap"})):
        status, err = call(gym, method, path, body)
        assert status == 400 and "locked" in err["error"], (path, err)
    for args in (("hint", "alg01"), ("cheat", "heapq")):
        cli = subprocess.run([sys.executable, "gym.py", *args], cwd=gym["root"], capture_output=True, text=True)
        assert cli.returncode != 0 and "locked" in cli.stdout + cli.stderr, args

    solution = (gym["root"] / "solutions" / ALG01).read_text()
    call(gym, "PUT", "/api/exercise/alg01/code", {"code": solution, "base": d["hash"]})
    run = call(gym, "POST", "/api/exercise/alg01/test")[1]
    assert run["ok"] and run["record"]["mock"] and not run["record"]["late"]
    item = call(gym, "GET", "/api/mock")[1]["mock"]["items"][0]
    assert item["passed"] and not item["late"] and item["seconds"] is not None

    status, end = call(gym, "POST", "/api/mock/end", {})
    assert status == 200 and end["summary"]["items"][0]["passed"] and not end["summary"]["abandoned"]
    assert call(gym, "GET", "/api/mock")[1]["mock"] is None
    assert call(gym, "GET", "/api/exercise/alg01")[1]["locked"] is False
    assert call(gym, "POST", "/api/exercise/alg01/hint")[0] == 200
    assert call(gym, "GET", "/api/cheatsheets")[0] == 200
    assert call(gym, "POST", "/api/mock/end", {})[0] == 400
    call(gym, "POST", "/api/exercise/alg01/reset")


def test_flashcards(gym):
    banks = call(gym, "GET", "/api/quiz/banks")[1]["banks"]
    assert len(banks) >= 9 and all(b["count"] > 0 for b in banks)
    topic = banks[1]["file"]
    card = call(gym, "POST", "/api/quiz/next", {"topic": topic, "core": True})[1]["card"]
    assert card["tag"] == "core" and card["answer"] and card["file"] == topic
    assert call(gym, "POST", "/api/quiz/answer", {"key": card["key"], "ok": False})[0] == 200
    assert call(gym, "POST", "/api/quiz/next", {"topic": topic, "core": True})[1]["card"]["key"] == card["key"]
    other = call(gym, "POST", "/api/quiz/next", {"topic": topic, "exclude": [card["key"]]})[1]["card"]
    assert other["key"] != card["key"]
    cards = call(gym, "GET", f"/api/quiz/bank/{topic}")[1]["cards"]
    assert len(cards) == banks[1]["count"] and any(c["record"] for c in cards)
    assert call(gym, "GET", "/api/quiz/bank/..%2Fsecrets")[0] == 400


def test_debugging_stub_runs_and_fails(gym):
    status, run = call(gym, "POST", "/api/exercise/db01/test")
    assert status == 200 and not run["untouched"] and not run["ok"] and run["failed"] > 0


def test_steps_notes_round_trip(gym):
    d = call(gym, "GET", "/api/exercise/alg01")[1]
    steps = d["notes"]
    assert [x["key"] for x in steps][:3] == ["clarify", "examples", "brute"] and not any(x["done"] or x["text"] for x in steps)
    steps[0].update(done=True, text="Input may be empty?\nReturn indices, not values.")
    steps[2]["text"] = "Check every pair: O(n^2)."
    assert call(gym, "PUT", "/api/exercise/alg01/notes", {"steps": steps})[0] == 200
    saved = (gym["root"] / ".gym" / "notes" / "alg01.md").read_text()
    assert "## [x] Clarify" in saved and "## [ ] Brute force" in saved
    again = call(gym, "GET", "/api/exercise/alg01")[1]["notes"]
    assert again[0]["done"] and again[0]["text"] == "Input may be empty?\nReturn indices, not values."
    assert again[2]["text"] == "Check every pair: O(n^2)." and not again[1]["done"]
    for x in steps:
        x.update(done=False, text="")
    call(gym, "PUT", "/api/exercise/alg01/notes", {"steps": steps})
    assert not (gym["root"] / ".gym" / "notes" / "alg01.md").exists()


def test_pattern_guides(gym):
    status, r = call(gym, "GET", "/api/exercise/alg01/guide")
    assert status == 200 and len(r["guides"]) == 2
    assert r["guides"][0]["title"].startswith("Pattern:") and r["guides"][0]["path"].endswith("01_arrays_hashing/README.md")
    assert r["guides"][1]["title"].startswith("Track:") and r["guides"][0]["markdown"].strip()


def test_cheat_sheets(gym):
    status, r = call(gym, "GET", "/api/cheatsheets")
    assert status == 200, r
    assert [s["key"] for s in r["sheets"]] == ["python", "algorithms", "cpp", "rust", "numpy", "pytorch"]
    assert [s["title"] for s in r["sheets"]] == ["Python", "Algorithms", "C++", "Rust", "NumPy", "PyTorch"]
    assert all(s["markdown"].startswith("# ") and len(s["sections"]) >= 10 for s in r["sheets"])
    assert call(gym, "GET", "/api/exercise/alg01")[1]["cheatsheet"] == "algorithms"
    assert call(gym, "GET", "/api/exercise/db01")[1]["cheatsheet"] == "pytorch"

    found = {x["key"]: x for x in call(gym, "POST", "/api/cheatsheets/search", {"query": "Dijkstra"})[1]["results"]}
    alg = found["algorithms"]
    assert alg["count"] >= 2 and "def dijkstra" in alg["markdown"], alg
    assert "def topo_order" not in alg["markdown"]  # one template per hit, not the whole code block
    assert found["numpy"]["count"] == 0 and found["numpy"]["markdown"] == ""

    rows = {x["key"]: x for x in call(gym, "POST", "/api/cheatsheets/search", {"query": "einsum attention scores"})[1]["results"]}
    md = rows["numpy"]["markdown"]
    assert rows["numpy"]["count"] == 1 and sum(ln.startswith("|") for ln in md.splitlines()) == 3, md  # header, separator, one row
    assert all(x["count"] == 0 for x in call(gym, "POST", "/api/cheatsheets/search", {"query": "zzqqxx"})[1]["results"])


def test_try_it_console(gym):
    d = call(gym, "GET", "/api/exercise/alg01")[1]
    solution = (gym["root"] / "solutions" / ALG01).read_text()
    call(gym, "PUT", "/api/exercise/alg01/code", {"code": solution.replace("    seen: dict", "    print('scanning', len(nums))\n    seen: dict", 1), "base": d["hash"]})
    status, r = call(gym, "POST", "/api/exercise/alg01/try", {"source": "two_sum([2, 7, 11, 15], 9)"})
    assert status == 200 and r["ok"] and r["value"] == "[0, 1]" and "scanning 4" in r["stdout"]
    r = call(gym, "POST", "/api/exercise/alg01/try", {"source": "x = two_sum([3, 3], 6)\nprint(x)"})[1]
    assert r["ok"] and r["value"] is None and r["stdout"].strip().endswith("[0, 1]")
    r = call(gym, "POST", "/api/exercise/alg01/try", {"source": "two_sum(None, 1)"})[1]
    assert not r["ok"] and "TypeError" in r["error"] and "alg01_two_sum.py" in r["error"] and "loader.py" not in r["error"]
    assert call(gym, "POST", "/api/exercise/alg01/try", {"source": "  "})[0] == 400


def test_compare_view(gym):
    status, r = call(gym, "POST", "/api/exercise/alg01/solution")
    assert status == 200 and "def two_sum" in r["reference"]
    assert ">>> SOLUTION" not in r["reference"] and "HINTS" not in r["reference"]
    assert "Complexity" in r["notes"] and not r["notes"].lstrip().startswith("#")


def test_infinite_loop_is_stopped(gym):
    call(gym, "POST", "/api/exercise/alg01/reset")
    d = call(gym, "GET", "/api/exercise/alg01")[1]
    loop = d["code"].replace("raise NotImplementedError", "while True:\n        pass")
    call(gym, "PUT", "/api/exercise/alg01/code", {"code": loop, "base": d["hash"]})
    status, run = call(gym, "POST", "/api/exercise/alg01/test")
    assert status == 200 and run["timed_out"] and not run["ok"]


def test_try_it_stops_an_infinite_loop(gym):
    status, r = call(gym, "POST", "/api/exercise/alg01/try", {"source": "two_sum([1, 2], 3)"})
    assert status == 200 and r["timed_out"] and not r["ok"]


def test_cli_still_works(gym):
    out = subprocess.run([sys.executable, "gym.py", "test", "alg01", "--solution"], cwd=gym["root"], capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    run = lambda *a: subprocess.run([sys.executable, "gym.py", *a], cwd=gym["root"], capture_output=True, text=True)
    out = run("mock", "--track", "alg", "--difficulty", "any", "--n", "1")
    assert out.returncode == 0 and "Mock round" in out.stdout, out.stdout + out.stderr
    assert "is running" in run("mock").stdout
    out = run("mock", "--end")
    assert out.returncode == 0 and "finished" in out.stdout, out.stdout + out.stderr
    assert run("mock", "--end").returncode != 0
    out = subprocess.run([sys.executable, "gym.py", "list", "alg"], cwd=gym["root"], capture_output=True, text=True)
    assert out.returncode == 0 and "alg01" in out.stdout
    out = run("cheat")
    assert out.returncode == 0 and "numpy" in out.stdout and "Graphs" in out.stdout, out.stdout + out.stderr
    out = run("cheat", "np", "einsum", "attention")
    assert out.returncode == 0 and "bhqd,bhkd->bhqk" in out.stdout and "Linear algebra" not in out.stdout, out.stdout
    out = run("cheat", "heappushpop")
    assert out.returncode == 0 and "Python" in out.stdout and "heapq.heappushpop" in out.stdout, out.stdout
    assert run("cheat", "torch", "zzqqxx").returncode != 0
