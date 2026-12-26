"""Take the pictures of the README again: python docs/images/make_screenshots.py [NAME ...]

The gym runs in a throwaway copy with made-up progress, so nobody's own progress is read, shown or changed.
Needs Chrome or Edge (see tooling_tests/browser.py), clang++ for the C++ picture, and cwebp to write the files.
"""

from __future__ import annotations

import base64
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tooling_tests"))
from browser import Browser  # noqa: E402

# Wrong on purpose, and quickly so: two pointers on a list that is not sorted; an index past the end.
NOT_SORTED = """    lo, hi = 0, len(nums) - 1
    while lo < hi:
        total = nums[lo] + nums[hi]
        if total == target:
            return [lo, hi]
        if total < target:
            lo += 1
        else:
            hi -= 1
    return []"""
ONE_TOO_FAR = """    for (int i = 0; i < ssize(nums); ++i)
        for (int j = i + 1; j <= ssize(nums); ++j)
            if (nums[i] + nums[j] == target) return {i, j};
    return {};"""

RUN = "void (async () => { setCode(getCode().replace(%s, () => %s)); await save(true); await runTests(); })()"
RESULT = "!S.busy && document.querySelector('#results').textContent.includes('two_sum')"

# name -> (width, height, page, [expression to run, or ("wait", condition)], element to cut out or None)
PICTURES = {
    "exercise": (1280, 760, "alg01", [RUN % (json.dumps("    raise NotImplementedError"), json.dumps(NOT_SORTED)), ("wait", RESULT)], None),
    "cpp": (1280, 760, "alg01@cpp", [RUN % (json.dumps("    throw NotImplemented();"), json.dumps(ONE_TOO_FAR)), ("wait", RESULT)], ".workspace"),
    "step-through": (
        1180,
        900,
        "learn/graph3",
        [
            "window.T = document.querySelector('.lesson-body .k-trace'); T.querySelector('[data-go=start]').click()",
            ("wait", "!T.querySelector('[data-go=next]').hidden"),
            "for (let i = 0; i < 26; i++) T.querySelector('[data-go=next]').click()",
        ],
        ".lesson-body .k-trace",
    ),
    "today": (1180, 900, "today", [], "#view-today"),
    "progress": (1180, 1000, "progress", [], "#view-progress"),
}


def made_up_progress(copy: Path) -> None:
    """Six weeks of somebody who practises most days: solved exercises, a few redos, finished lessons."""
    rng = random.Random(7)
    now = datetime.now().replace(microsecond=0)
    minutes = {}
    for path in sorted((copy / "solutions").rglob("*.py")):
        head = path.read_text().split("\n", 1)[0]
        if " min)" in head and "learn" not in path.parts:
            minutes[path.name.split("_")[0]] = int(head.rsplit("·", 1)[1].split()[0])
    order = [f"{k}{n:02d}" for k, last in (("py", 14), ("alg", 41), ("np", 12), ("pt", 9), ("ar", 4), ("un", 3)) for n in range(1, last + 1)]
    rng.shuffle(order)
    exercises: dict[str, dict] = {}
    for k, ex_id in enumerate(order[:58]):
        when, passes, clean = now - timedelta(days=int(41 - k * 0.7), hours=rng.randint(1, 5)), [], 0
        while when < now:
            hints = rng.choice([0, 0, 0, 1, 2]) if not passes else 0
            pace = [1.2, 0.95, 0.75, 0.6][min(len(passes), 3)] * rng.uniform(0.75, 1.2)
            passes.append({"date": when.isoformat(), "seconds": int(minutes[ex_id] * 60 * pace), "hints": hints, "solution_seen": False, "late": False, "mock": False, "hash": "-"})
            clean = 0 if hints or pace > 1.5 else clean + 1
            when += timedelta(days=[2, 3, 7, 21, 60][min(clean, 4)], hours=rng.randint(0, 9))
            if (now - when).days <= 1 and rng.random() < 0.6:
                break  # due today, not done yet
        exercises[ex_id] = {"passes": passes, "started": None, "hints_seen": 0, "solution_seen": False}
    lessons = ["run1", "cost1", "cost2", "pyds1", "pyds2", "pyds3", "hash1", "hash2", "two1", "two2", "win1", "stk1"]
    done = {x: {"done": (now - timedelta(days=30 - 2 * k)).isoformat(), "studied": (now - timedelta(days=30 - 2 * k)).isoformat()} for k, x in enumerate(lessons)}
    state = {"version": 1, "exercises": exercises, "learn": {"level": "standard", "knows": {"cpp": "used"}, "lessons": done}}
    (copy / ".gym").mkdir()
    (copy / ".gym" / "state.json").write_text(json.dumps(state))


def shoot(b: Browser, url: str, name: str) -> None:
    width, height, page, steps, element = PICTURES[name]
    b.send("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=2, mobile=False)
    b.goto(f"{url}/#{page}")
    b.wait("S.list && [...document.querySelectorAll('main > section')].some((x) => !x.hidden && x.textContent.trim().length > 40)")
    b.wait(f"!{json.dumps(page)}.match(/^alg/) || (S.detail && S.detail.id === {json.dumps(page)})")
    if page.startswith("learn"):
        b.wait("document.querySelector('.lesson-body .k-trace')")
    for step in steps:
        b.wait(step[1], 40) if isinstance(step, tuple) else b.js(step)
    if element:
        b.js(f"document.querySelector({json.dumps(element)}).scrollIntoView({{ block: 'start' }})")
    b.js("new Promise((r) => setTimeout(r, 700))")
    options = {"format": "png"}
    if element:
        box = b.js(f"(() => {{ const r = document.querySelector({json.dumps(element)}).getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }})()")
        x, y = max(0, box[0]), max(0, box[1])
        options["clip"] = {"x": x, "y": y, "width": min(box[2], width - x), "height": min(box[1] + box[3], height) - y, "scale": 1}
    png = Path(tempfile.gettempdir()) / f"gethired-{name}.png"
    png.write_bytes(base64.b64decode(b.send("Page.captureScreenshot", **options)["data"]))
    subprocess.run(["cwebp", "-quiet", "-q", "88", str(png), "-o", str(HERE / f"{name}.webp")], check=True)
    png.unlink()
    print(f"{name}.webp  {(HERE / f'{name}.webp').stat().st_size // 1024} KB", *b.take_errors())


def main() -> None:
    names = sys.argv[1:] or list(PICTURES)
    with tempfile.TemporaryDirectory(prefix="gethired-pictures-") as tmp:
        copy = Path(tmp) / "GetHired-CS"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", ".gym", "__pycache__", "docs"))
        made_up_progress(copy)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        server = subprocess.Popen([sys.executable, "gym.py", "gui", "--no-browser", "--port", "0"], cwd=copy, stdout=subprocess.PIPE, text=True, env=env)
        try:
            url = next(w for line in server.stdout for w in line.split() if w.startswith("http")).rstrip("/")
            with Browser() as b:
                for name in names:
                    shoot(b, url, name)
        finally:
            server.terminate()
            server.wait()


if __name__ == "__main__":
    main()
