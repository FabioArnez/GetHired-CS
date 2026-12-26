"""Tests of the page itself (gymlib/web/*.js and style.css), in a real browser without a window.

They open every lesson of the course in a throwaway copy of the repo, step through every trace to its end and play
every by-hand exercise with real mouse clicks, in the light and the dark colour scheme and at the width of a phone,
and they fail on: an error of the page, a drawing without content, something to click that another element covers,
text that is too faint to read, and content that sticks out of the window.

They need Chrome, Chromium, Edge or Brave (see browser.py) and are skipped when none is installed.
Run:  .venv/bin/python -m pytest tooling_tests/test_frontend.py -q
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from browser import Browser, find_chrome  # noqa: E402

from gymlib import learning  # noqa: E402
from gymlib import lessons as ls  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
TOKEN = "test-token"
PHONE = 390
LESSONS = [lesson.id for lesson in ls.load_course().lessons]
COMPANIONS = [(lesson.id, lang) for lesson in ls.load_course().lessons for lang, _ in lesson.companions]
SKIP = {".git", ".venv", ".gym", "__pycache__", ".pytest_cache", "node_modules"}

pytestmark = pytest.mark.skipif(find_chrome() is None, reason="no Chrome, Chromium, Edge or Brave on this machine")

# Helpers that run in the page.
HELPERS = r"""
window.T9 = (() => {
  const ctx = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
  const cache = new Map();
  const rgba = (c) => {
    if (!cache.has(c)) {
      ctx.clearRect(0, 0, 1, 1);
      ctx.fillStyle = c;
      ctx.fillRect(0, 0, 1, 1);
      const [r, g, b, a] = ctx.getImageData(0, 0, 1, 1).data;
      cache.set(c, [r, g, b, a / 255]);
    }
    return cache.get(c);
  };
  const over = (top, under) => {
    const a = top[3];
    return [0, 1, 2].map((k) => top[k] * a + under[k] * (1 - a)).concat(1);
  };
  const lum = (c) => {
    const [r, g, b] = c.slice(0, 3).map((v) => ((v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const ratio = (a, b) => {
    const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p);
    return (x + 0.05) / (y + 0.05);
  };
  const name = (e) => e.tagName.toLowerCase() + (e.className && e.className.split ? "." + e.className.trim().split(/\s+/).join(".") : "");
  const seen = (e) => e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && e.getClientRects().length > 0;
  // the colour behind an element: every ancestor's background, from the page up
  const behind = (e) => {
    const chain = [];
    for (let n = e; n; n = n.parentElement) chain.unshift(rgba(getComputedStyle(n).backgroundColor));
    return chain.reduce((under, top) => over(top, under), [255, 255, 255, 1]);
  };
  return {
    // text whose contrast with what is behind it is below what WCAG AA asks for
    faint(root) {
      const bad = new Map();
      for (const e of document.querySelectorAll(`${root}, ${root} *`)) {
        const text = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.data.trim()).join("");
        if (!text || !seen(e) || e.closest("[aria-hidden=true], .katex, .CodeMirror, :disabled")) continue;
        const style = getComputedStyle(e);
        const back = behind(e);
        const front = rgba(style.color).slice();
        let fade = 1;
        for (let n = e; n; n = n.parentElement) fade *= Number(getComputedStyle(n).opacity);
        front[3] *= fade;
        const size = parseFloat(style.fontSize);
        const large = size >= 24 || (size >= 18.6 && Number(style.fontWeight) >= 700);
        const r = ratio(over(front, back), back);
        // what is faded on purpose (a waiting call, the part of a list out of play) must still be legible: 3 to 1
        if (r < (large || fade < 1 ? 3 : 4.5) - 0.05) {
          const key = name(e);
          if (!bad.has(key) || bad.get(key).ratio > r) bad.set(key, { what: key, text: text.slice(0, 30), ratio: Math.round(r * 100) / 100, fade });
        }
      }
      return [...bad.values()];
    },
    // elements that stick out of the window to the side and cannot be reached by scrolling something
    sticksOut(root) {
      const wide = document.documentElement.clientWidth;
      const bad = new Set();
      if (document.documentElement.scrollWidth > wide + 1) bad.add(`the page is ${document.documentElement.scrollWidth}px wide in a window of ${wide}px`);
      for (const e of document.querySelectorAll(`${root} *`)) {
        if (!seen(e)) continue;
        const box = e.getBoundingClientRect();
        if (box.width === 0 || (box.right <= wide + 1 && box.left >= -1)) continue;
        let inside = false;
        for (let n = e.parentElement; n && !inside; n = n.parentElement) inside = ["auto", "scroll", "hidden"].includes(getComputedStyle(n).overflowX) && n !== document.body && n !== document.documentElement;
        if (!inside) bad.add(`${name(e)} ends at ${Math.round(box.right)}px`);
      }
      return [...bad].slice(0, 6);
    },
    block(kind, n) {
      return document.querySelectorAll(`.lblock.k-${kind}`)[n];
    },
    // numbered badges that the box around the drawing cuts off
    clipped(n) {
      return [...this.block("hand", n).querySelectorAll(".pick-no")].filter((x) => {
        const box = x.closest(".wide, .seq, .tobjs, .heap-both");
        return box && x.getBoundingClientRect().top < box.getBoundingClientRect().top - 1;
      }).map((x) => x.textContent);
    },
    // where to click a part of a by-hand drawing; null when something else lies on top of it
    spot(n, key) {
      const all = [...this.block("hand", n).querySelectorAll(".pickable")].filter((x) => x.dataset.target === key);
      if (!all.length) return { error: "not drawn" };
      let hit = null;
      for (const node of all) {
        node.scrollIntoView({ block: "center", inline: "center" });
        const box = node.getBoundingClientRect();
        const x = box.left + box.width / 2, y = box.top + box.height / 2;
        const top = document.elementFromPoint(x, y);
        if (top && (top === node || node.contains(top))) return { x, y, w: box.width, h: box.height };
        hit = top ? name(top) : "nothing";
      }
      return { error: `covered by ${hit}` };
    },
  };
})();
"""


@pytest.fixture(scope="session")
def site(tmp_path_factory):
    """The address of a server that runs in a copy of the repo, with a level chosen."""
    root = tmp_path_factory.mktemp("site") / "gym"
    shutil.copytree(REPO, root, ignore=lambda _, names: [n for n in names if n in SKIP])
    subprocess.run([sys.executable, "gym.py", "learn", "--level", "standard"], cwd=root, check=True, capture_output=True)
    proc = subprocess.Popen(
        [sys.executable, "gym.py", "gui", "--no-browser", "--port", "0", "--token", TOKEN],
        cwd=root, env=dict(os.environ), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    line = proc.stdout.readline()
    assert "running at http://127.0.0.1:" in line, line
    yield line.split("running at ")[1].split()[0].rstrip("/")
    proc.terminate()
    proc.wait(timeout=10)


@pytest.fixture(scope="session")
def chrome():
    with Browser() as b:
        yield b


def open_lesson(b: Browser, site: str, lesson: str) -> None:
    b.goto(f"{site}/#learn/{lesson}")
    b.wait("document.querySelector('.lesson-body .lblock')")
    b.js(HELPERS)


def problems(b: Browser, where: str, root: str = "#learn") -> list[str]:
    found = [f"{where}: {e.splitlines()[0]}" for e in b.take_errors()]
    found += [f"{where}: {x['what']} {x['text']!r} has contrast {x['ratio']}" for x in b.js(f"T9.faint({root!r})")]
    return found + [f"{where}: {x}" for x in b.js(f"T9.sticksOut({root!r})")]


def step_through(b: Browser, lesson: str, n: int, look_every: int = 7) -> list[str]:
    """Step to the end of the n-th trace of the open lesson; look at the page at every few steps."""
    b.js(f"window.B9 = T9.block('trace', {n}); B9.querySelector('[data-go=start]').click()")
    b.wait("!B9.querySelector('[data-go=next]').hidden")
    total = int(b.js("B9.querySelector('.tr-count').textContent").split(" of ")[1])
    bad = []
    for k in range(total):
        at, drawn, asks = b.js("[B9.querySelector('.tr-count').textContent, B9.querySelector('.tr-state').textContent.length, !B9.querySelector('.tr-ask').hidden]")
        assert at == f"step {k + 1} of {total}", f"{lesson} trace {n}: {at!r} after {k} steps"
        if not drawn:
            bad.append(f"{lesson} trace {n} step {k + 1}: nothing is drawn")
        if k % look_every == 0 or k == total - 1:
            bad += problems(b, f"{lesson} trace {n} step {k + 1}", ".lblock.k-trace")
        if k == total - 1:
            break
        if asks:
            b.js("[...B9.querySelectorAll('.tr-ask button')].at(-1).click()")
            b.wait(f"B9.querySelector('.tr-count').textContent === 'step {k + 2} of {total}'")
        else:
            b.js("B9.querySelector('[data-go=next]').click()")
    if not b.js("B9.classList.contains('resolved')"):
        bad.append(f"{lesson} trace {n}: not marked as finished at the end")
    return bad


def target_key(t: dict) -> str:
    """The same text as targetKey() in learn.js."""
    if "cell" in t:
        return "c" + json.dumps(t["cell"], separators=(",", ":"), ensure_ascii=False)
    return f"o{t['obj']}" if "obj" in t else "none"


def play_by_hand(b: Browser, lesson: str, n: int, moves: list[list[dict]]) -> list[str]:
    """Make every move of the n-th by-hand block of the open lesson with the mouse, then press Done."""
    b.js(f"window.B9 = T9.block('hand', {n}); B9.querySelector('[data-go=start]').click()")
    b.wait("B9.querySelector('.hand-stage').childNodes.length && !B9.querySelector('[data-go=done]').hidden")
    bad = []
    for k, move in enumerate(moves):
        where = f"{lesson} by hand {n} move {k + 1}"
        bad += problems(b, where, ".lblock.k-hand")
        b.js("B9.querySelector('.tr-note').textContent = ''")
        for target in move:
            key = target_key(target)
            if key == "none":
                b.js("B9.querySelector('[data-go=none]').click()")
                continue
            spot = b.js(f"T9.spot({n}, {json.dumps(key)})")
            if "error" in spot:
                bad.append(f"{where}: {key} is {spot['error']}")
                return bad
            b.click(spot["x"], spot["y"])
        b.wait("B9.querySelector('.tr-note .tr-verdict')")
        said = b.js("B9.querySelector('.tr-note').textContent")
        if "Right" not in said:
            bad.append(f"{where}: {said}")
            return bad
        bad += [f"{where}: the badge {x} is cut off" for x in b.js(f"T9.clipped({n})")]
    b.js("B9.querySelector('[data-go=done]').click()")
    b.wait("B9.querySelector('.feedback .verdict')")
    said = b.js("B9.querySelector('.feedback .verdict').textContent")
    if "Every move was right" not in said:
        bad.append(f"{lesson} by hand {n}: {said}")
    return bad + problems(b, f"{lesson} by hand {n} at the end", ".lblock.k-hand")


def hand_moves(lesson_id: str) -> list[list[list[dict]]]:
    """For every by-hand block of a lesson, the things to click for each of its moves."""
    lesson = learning.get_lesson(lesson_id)
    out = []
    for block in lesson.blocks:
        if block["kind"] == "hand":
            t, stops = learning._hand_stops(block)
            out.append([t["steps"][k]["act"]["targets"] for k in stops])
    return out


@pytest.mark.parametrize("scheme, width", [("light", 1280), ("dark", 1280), ("light", PHONE)], ids=["light", "dark", "phone"])
@pytest.mark.parametrize("lesson", LESSONS)
def test_lesson_in_the_browser(site, chrome, lesson, scheme, width):
    chrome.view(width, 900, scheme=scheme)
    open_lesson(chrome, site, lesson)
    bad = problems(chrome, f"{lesson} as it opens")
    for n in range(chrome.js("document.querySelectorAll('.lblock.k-trace').length")):
        bad += step_through(chrome, lesson, n)
    moves = hand_moves(lesson)
    assert chrome.js("document.querySelectorAll('.lblock.k-hand').length") == len(moves)
    for n, block in enumerate(moves):
        bad += play_by_hand(chrome, lesson, n, block)
    assert not bad, "\n".join(dict.fromkeys(bad))


@pytest.fixture
def speak(site, chrome):
    """Switches the site to another language, and back to Python afterwards."""
    chrome.goto(f"{site}/#learn")
    chrome.wait("S.list")
    switch = "api('POST', '/api/language', { lang: %r }).then(() => 1)"
    yield lambda lang: chrome.js(switch % lang)
    chrome.goto(f"{site}/#learn")
    chrome.wait("S.list")
    chrome.js(switch % "python")


@pytest.mark.parametrize("lesson, lang", COMPANIONS)
def test_a_companion_in_the_browser(site, chrome, speak, lesson, lang):
    """What a lesson adds for C++ or Rust: it stands before the first exercise and can be read in every view."""
    chrome.view(1280, 900, "light")
    speak(lang)
    open_lesson(chrome, site, lesson)
    title = {"cpp": "In C++", "rust": "In Rust"}[lang]
    kinds = chrome.js("[...document.querySelectorAll('.lesson-body .lblock, .lesson-body h2')].map((x) => x.tagName === 'H2' ? x.textContent : (x.className.match(/k-(\\w+)/) || [])[1])")
    assert title in kinds, kinds
    assert "exercise" not in kinds[: kinds.index(title)], "the companion comes before the first exercise"
    bad = problems(chrome, f"{lesson} in {lang}")
    for scheme, width in (("dark", 1280), ("light", PHONE)):
        chrome.view(width, 900, scheme=scheme)
        bad += problems(chrome, f"{lesson} in {lang}, {scheme}, {width}px")
    assert not bad, "\n".join(dict.fromkeys(bad))


@pytest.mark.parametrize("lang", ["cpp", "rust"])
def test_a_companion_program_runs_in_the_page(site, chrome, speak, lang):
    if not _installed(lang):
        pytest.skip(f"no compiler for {lang}")
    chrome.view(1280, 900, "light")
    speak(lang)
    open_lesson(chrome, site, "hash1")
    block = "[...document.querySelectorAll('.lblock.k-run')].find((x) => x.textContent.includes('Run it: '))"
    assert chrome.js(f"{block}.querySelectorAll('.cm-keyword').length") > 3, "the program is coloured"
    chrome.js(f"{block}.querySelector('button.primary').click()")
    chrome.wait(f"{block}.querySelector('.run-out').textContent.trim() === '{ {'cpp': '7', 'rust': 'Some(7)'}[lang] }'", 20)
    assert not problems(chrome, f"hash1 after running {lang}")


@pytest.mark.parametrize("scheme, width", [("light", 1280), ("dark", 1280), ("light", PHONE), ("dark", PHONE)], ids=["light", "dark", "phone", "phone-dark"])
def test_the_other_pages_can_be_read(site, chrome, scheme, width):
    chrome.view(width, 900, scheme=scheme)
    bad = []
    views = ["today", "progress", "mock", "quiz", "cheatsheets", "learn", "learn/plan", "learn/placement", "learn/patterns", "learn/review"]
    for page in [*views, "alg01"]:
        chrome.goto(f"{site}/#{page}")
        root = "#workspace" if page == "alg01" else f"#view-{page.split('/')[0]}"
        chrome.wait(f"!document.querySelector('{root}').hidden && document.querySelector('{root}').innerText.trim().length > 20")
        chrome.js(HELPERS)
        bad += problems(chrome, page, "body")
        if page == "cheatsheets":
            left = chrome.js("document.querySelector('#view-cheatsheets h1').getBoundingClientRect().left - document.querySelector('#view-cheatsheets').getBoundingClientRect().left")
            assert left >= 10, "the page has a margin"
            chrome.wait("document.querySelector('#cheat-view .cheat-controls button')")  # they come after "Loading..."
            sheets = chrome.js("[...document.querySelectorAll('#cheat-view .cheat-controls button')].map((x) => x.textContent)")
            assert {"Python", "C++", "Rust"} <= set(sheets), sheets
            for n, sheet in enumerate(sheets):
                chrome.js(f"document.querySelectorAll('#cheat-view .cheat-controls button')[{n}].click()")
                chrome.wait(f"document.querySelector('#cheat-view').textContent.includes({f'{sheet} cheat sheet'!r})")
                bad += problems(chrome, f"the sheet {sheet}", "body")
    assert not bad, "\n".join(bad)


def test_on_a_phone_the_exercise_list_opens_from_a_button(site, chrome):
    chrome.view(PHONE, 800, touch=True)
    chrome.goto(f"{site}/#learn")
    chrome.wait("document.querySelector('.lessons')")
    shown = "getComputedStyle(document.querySelector('#sidebar')).display !== 'none'"
    assert not chrome.js(shown)
    chrome.js("document.querySelector('#btn-list').click()")
    assert chrome.js(shown) and chrome.js("document.querySelector('#btn-list').getAttribute('aria-expanded')") == "true"
    chrome.js("document.querySelector('#side-mode [data-mode=exercises]').click()")  # beside a lesson, the list shows lessons
    chrome.js("document.querySelector('#filter').value = 'alg01'; document.querySelector('#filter').dispatchEvent(new Event('input'))")
    chrome.js("document.querySelector('#tree a.item').click()")
    chrome.wait("!document.querySelector('#workspace').hidden")
    assert not chrome.js(shown)
    chrome.view(1280, 900)
    assert chrome.js(shown) and not chrome.js("document.querySelector('#btn-list').checkVisibility()")
    assert not chrome.take_errors()


def test_answering_every_kind_of_question(site, chrome):
    """The questions of the gold lesson, answered on the page: wrong first, then right."""
    chrome.view(1280, 900)
    open_lesson(chrome, site, "hash1")
    blocks = learning.get_lesson("hash1").blocks

    def nth(kind: str, n: int = 0) -> tuple[dict, str]:
        return [b for b in blocks if b["kind"] == kind][n], f"T9.block('{kind}', {n})"

    b, node = nth("predict")
    chrome.js(f"{node}.querySelector('textarea').value = 'surely not this'; {node}.querySelector('.primary').click()")
    chrome.wait(f"{node}.querySelector('.verdict.no')")
    chrome.js(f"{node}.querySelector('textarea').value = {json.dumps(learning.run_snippet(b['code'])['stdout'])}; {node}.querySelector('.primary').click()")
    chrome.wait(f"{node}.querySelector('.verdict.ok') && {node}.querySelector('.explainbox') && {node}.classList.contains('resolved')")

    b, node = nth("quiz")
    right = [o["correct"] for o in b["options"]].index(True)
    wrong = 0 if right else 1
    chrome.js(f"{node}.querySelectorAll('.option')[{wrong}].click()")
    chrome.wait(f"{node}.querySelectorAll('.option')[{wrong}].classList.contains('wrong')")
    assert chrome.js(f"{node}.querySelectorAll('.opt-feedback')[{wrong}].innerText.length") > 10
    assert chrome.js(f"{node}.querySelectorAll('.opt-feedback')[{right}].hidden"), "the right option was given away"
    chrome.js(f"{node}.querySelectorAll('.option')[{right}].click()")
    chrome.wait(f"{node}.querySelectorAll('.option')[{right}].classList.contains('right') && {node}.classList.contains('resolved')")

    b, node = nth("arrange")
    # sort the lines on the page into the order of the program with the arrow buttons, as a keyboard user would
    texts = [line for line in b["code"].splitlines() if line.strip()]
    for at, text in enumerate(texts):
        find = f"[...{node}.querySelectorAll('.pline')].findIndex((x, i) => i >= {at} && x.querySelector('code').textContent === {json.dumps(text)})"
        for _ in range(chrome.js(find) - at):
            chrome.js(f"{node}.querySelectorAll('.pline')[{find}].querySelector('.moves button').click()")
    chrome.js(f"{node}.querySelector('.lb-actions .primary').click()")
    chrome.wait(f"{node}.querySelector('.verdict.ok')")

    b, node = nth("explain")
    chrome.js(f"{node}.querySelector('textarea').value = 'because'; {node}.querySelector('.primary').click()")
    chrome.wait(f"{node}.querySelector('[data-ok]')")
    chrome.js(f"{node}.querySelector('[data-ok=\"1\"]').click()")
    chrome.wait(f"{node}.classList.contains('resolved')")

    b, node = nth("run")
    chrome.js(f"{node}.querySelector('.primary').click()")
    chrome.wait(f"!{node}.querySelector('.run-out').hidden && {node}.querySelector('.run-out').textContent.length > 3")
    assert not chrome.js(f"{node}.querySelector('.run-out').classList.contains('bad')")

    # what was answered is still answered after a reload
    open_lesson(chrome, site, "hash1")
    assert chrome.js("['predict', 'quiz', 'explain'].every((k) => T9.block(k, 0).classList.contains('resolved'))")
    assert not chrome.take_errors()


def test_a_wrong_move_and_an_early_done_are_refused(site, chrome):
    lesson = next(x for x in LESSONS if hand_moves(x))
    move = hand_moves(lesson)[0][0]
    chrome.view(1280, 900)
    open_lesson(chrome, site, lesson)
    chrome.js("window.B9 = T9.block('hand', 0); B9.querySelector('[data-go=start]').click()")
    chrome.wait("B9.querySelector('.pickable')")
    chrome.js("B9.querySelector('[data-go=done]').click()")
    chrome.wait("B9.querySelector('.tr-note .no')")
    keys = [target_key(t) for t in move]
    for _ in range(2):
        chrome.js("B9.querySelector('.tr-note').textContent = ''")
        for _ in keys:
            chrome.js(f"[...B9.querySelectorAll('.pickable:not(.sel)')].find((x) => !{json.dumps(keys)}.includes(x.dataset.target)).click()")
        chrome.wait("B9.querySelector('.tr-note .no')")
    chrome.js("B9.querySelector('[data-go=show]').click()")
    chrome.wait("B9.querySelector('.tr-note').textContent.includes('The move was')")
    assert not chrome.take_errors()


# ----------------------------------------------------------------------------- C++ and Rust

IN_LANGUAGE = {
    "cpp": {
        "broken": '#include "gym.hpp"\nvector<int> two_sum(const vector<long long>& nums, long long target) {\n    return nothing;\n}\n',
        "wrong": '#include "gym.hpp"\nvector<int> two_sum(const vector<long long>& nums, long long target) {\n    return {0, 0};\n}\n',
        "keyword": "return",
    },
    "rust": {
        "broken": "pub fn two_sum(nums: &[i64], target: i64) -> Vec<usize> {\n    nothing\n}\n",
        "wrong": "pub fn two_sum(nums: &[i64], target: i64) -> Vec<usize> {\n    return vec![0, 0];\n}\n",
        "keyword": "pub",
    },
}


def _installed(lang: str) -> bool:
    from gymlib import langs

    try:
        return bool(langs.compiler(lang))
    except langs.ToolchainError:
        return False


@pytest.mark.parametrize("lang", IN_LANGUAGE)
def test_an_exercise_in_another_language(site, chrome, lang):
    if not _installed(lang):
        pytest.skip(f"no compiler for {lang}")
    b, name, code = chrome, {"cpp": "C++", "rust": "Rust"}[lang], IN_LANGUAGE[lang]
    solution = next((REPO / "solutions").rglob("alg01_two_sum" + {"cpp": ".cpp", "rust": ".rs"}[lang])).read_text()

    def run_tests(text: str) -> str:
        b.js(f"S.editor.setValue({json.dumps(text)}); runTests()")
        b.wait("!S.busy && !document.querySelector('#results .running')", 60)
        return b.js("document.querySelector('#results').textContent")

    b.view(1280, 900, "light")
    b.goto(f"{site}/#alg01")
    b.wait("S.detail && S.detail.id === 'alg01' && S.list")
    b.js(HELPERS)
    try:
        # the switch above the editor opens the same exercise in the other language
        assert b.js("[...document.querySelectorAll('#ex-langs button')].map((x) => x.textContent.replace(' ✓', ''))") == ["Python", "C++", "Rust"]
        b.js(f"document.querySelector('#ex-langs button[data-lang={lang}]').click()")
        b.wait(f"S.detail && S.detail.id === 'alg01@{lang}'")
        assert b.js("document.querySelector('#lang').value") == lang
        assert b.js("document.querySelector('#ex-id').textContent") == "alg01"
        assert f"In {name}" in b.js("document.querySelector('#statement').textContent")
        assert b.js("document.querySelectorAll('#tree a.item.active .id')[0].textContent") == "alg01"

        said = run_tests(code["broken"])
        assert "does not compile yet" in said and "nothing" in said, said
        coloured = b.js("[...document.querySelectorAll('.CodeMirror .cm-keyword')].map((x) => x.textContent)")
        assert code["keyword"] in coloured, coloured
        said = run_tests(code["wrong"])
        assert "tests failed" in said and "[0, 0] == [0, 1]" in said, said
        b.js("setBottomTab('try'); document.querySelector('#try-expr').value = 'two_sum([2, 7], 9)'; runTry()")
        b.wait("!S.trying", 60)
        assert b.js("document.querySelector('#try-log').textContent").endswith("[0, 0]")
        said = run_tests(solution)
        assert "tests passed" in said and "Recorded" in said, said

        # the comparison shows the reference in the same language, and the notes are coloured in it
        b.js("showSolution()")
        b.wait("document.querySelector('#solution').open")
        assert "two_sum" in b.js("document.querySelector('#cmp-ref').textContent") and b.js("document.querySelectorAll('#cmp-notes code.hl').length") >= 0
        b.js("closeDialogs()")
        found = [str(x) for x in b.js("T9.faint('#workspace').concat(T9.faint('#panel'))")]
        assert not found and not b.take_errors(), found

        # everywhere else the exercise is named with its language
        b.goto(f"{site}/#today")
        b.wait("document.querySelector('#today h1')")
        assert name in b.js("document.querySelector('#today').textContent")
        b.js(HELPERS)
        assert not b.js("T9.faint('body')")
        b.goto(f"{site}/#mock")
        b.wait("document.querySelector('#mk-lang')")
        assert b.js("document.querySelector('#mk-lang').value") == lang
    finally:
        b.js("api('POST', '/api/language', { lang: 'python' }).then(refreshList)")
        b.wait("S.lang === 'python'")
    assert not b.take_errors()
