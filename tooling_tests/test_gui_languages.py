"""Tests of what the page does for somebody who works in C++ or Rust, in a real browser (see test_frontend.py)."""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from browser import find_chrome  # noqa: E402
from test_frontend import HELPERS, chrome, open_lesson, problems, site, speak  # noqa: E402, F401

from gymlib import langs  # noqa: E402
from gymlib.catalog import load_catalog  # noqa: E402
from gymlib.langs import LANGS  # noqa: E402

pytestmark = pytest.mark.skipif(find_chrome() is None, reason="no Chrome, Chromium, Edge or Brave on this machine")

# what lies on top of what in the header of an exercise, and how much of the title can be read
HEADER = """(() => {
  const box = (e) => e.getBoundingClientRect();
  const shown = [...document.querySelectorAll('.exhead .extitle > *, .exhead .exactions > *')].filter((e) => e.checkVisibility() && box(e).width);
  const hit = [];
  shown.forEach((a, i) => shown.slice(i + 1).forEach((b) => {
    const [p, q] = [box(a), box(b)];
    if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) hit.push(`${a.id || a.className} and ${b.id || b.className}`);
  }));
  const t = document.querySelector('#ex-title');
  return { hit, title: [Math.round(box(t).width), t.scrollWidth] };
})()"""


def open_exercise(b, site, ex_id):
    b.goto(f"{site}/#{ex_id}")
    b.wait(f"S.detail && S.detail.id === {json.dumps(ex_id)} && S.list")
    b.js(HELPERS)


@pytest.mark.parametrize("width", [1120, 1280, 1366, 1440, 1600, 1920])
@pytest.mark.parametrize("ex_id", ["np01", "alg05", "alg05@cpp", "alg31@rust"])
def test_the_header_of_an_exercise_has_room_for_its_title(site, chrome, speak, ex_id, width):
    chrome.view(width, 900, "light")
    open_exercise(chrome, site, ex_id)
    found = chrome.js(HEADER)
    assert not found["hit"], found
    assert found["title"][0] >= min(found["title"][1], 160), found


def test_the_language_switch_shows_what_is_open(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    speak("rust")
    top = "[document.querySelector('#lang').selectedOptions[0].textContent, document.querySelector('#lang').disabled]"
    active = "[...document.querySelectorAll('#tree a.item.active .id')].map((x) => x.textContent)"
    open_exercise(b, site, "alg01@cpp")
    assert b.js(top) == ["C++", False] and b.js(active) == ["alg01"]
    assert b.js("S.lang") == "rust", "following a link does not change the language you work in"
    open_exercise(b, site, "np01")
    assert b.js(top) == ["Python only", True]
    b.goto(f"{site}/#today")
    b.wait("document.querySelector('#today h1')")
    assert b.js(top) == ["Rust", False]


def test_the_filter_reads_words_and_status(site, chrome, speak):
    b = chrome
    b.goto(f"{site}/#today")
    b.wait("S.list && document.querySelector('#tree a.item')")
    look = """(() => { const set = (id, v) => { document.querySelector(id).value = v; };
      set('#filter', %r); set('#filter-status', %r); set('#filter-diff', %r); renderTree();
      return [...document.querySelectorAll('#tree a.item .id')].map((x) => x.textContent); })()"""
    group = {e["base_id"] for e in b.js("S.list.exercises") if e["group"] == "03_sliding_window"}
    found = b.js(look % ("sliding window", "", ""))
    assert group <= set(found) and len(group) == 5 and "alg02" not in found
    assert b.js(look % ("window SLIDING", "", "")) == found, "the order of the words does not matter"
    pointers = {e["base_id"] for e in b.js("S.list.exercises") if e["group"] == "02_two_pointers"}
    assert pointers <= set(b.js(look % ("two pointers", "", "")))
    hard = {e["base_id"] for e in b.js("S.list.exercises") if e["difficulty"] == "hard"}
    assert set(b.js(look % ("", "", "hard"))) == hard
    assert b.js(look % ("", "solved", "")) == []
    b.js(look % ("", "", ""))


def test_a_lesson_keeps_its_place_and_what_was_typed(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    speak("python")
    open_lesson(b, site, "hash1")
    b.js("document.querySelector('.lblock.k-explain textarea.answer').value = 'my own words'")
    b.js("document.querySelectorAll('.lblock.k-quiz')[0].scrollIntoView({ block: 'start' })")
    # the place: which block is at the top, and how far it is scrolled
    where = "(() => { rememberPlace(); const p = L.places[placeKey(L.lesson)]; return [p.key, Math.round(p.offset)]; })()"
    before = b.js(where)
    typed = "document.querySelector('.lblock.k-explain textarea.answer').value"

    b.js("focusCheat()")
    b.wait("S.side && document.querySelector('#panel .cheat-body h2, #panel .cheat-body h3')")
    assert not b.js("document.querySelector('#view-learn').hidden"), "the cheat sheet opens beside the lesson"
    b.js("closeSide()")
    assert b.js("document.querySelector('#panel').hidden") and b.js(typed) == "my own words"

    b.js("setLanguage('rust')")
    b.wait("S.lang === 'rust' && [...document.querySelectorAll('.lesson-body h2')].some((x) => x.textContent === 'In Rust')")
    after = b.js(where)
    assert after[0] == before[0] and abs(after[1] - before[1]) <= 3, (before, after)
    assert b.js(typed) == "my own words"

    b.js("location.hash = '#alg01'")
    b.wait("S.detail && S.detail.base_id === 'alg01'")
    b.js("location.hash = '#learn/hash1'")
    b.wait("L.lesson && L.lesson.id === 'hash1' && document.querySelector('.lesson-body .lblock') && !S.detail")
    after = b.js(where)
    assert after[0] == before[0] and abs(after[1] - before[1]) <= 3 and b.js(typed) == "my own words"
    assert not b.take_errors()


def test_the_level_is_asked_in_two_questions(site, chrome, speak):
    b = chrome
    speak("rust")
    b.goto(f"{site}/#learn")
    b.wait("document.querySelector('#knows-ask')")
    b.js("document.querySelector('#knows-ask').click()")
    form = b.js("document.querySelector('#level-form').textContent")
    assert "How well do you know Rust?" in form and "Python" not in form
    b.js(HELPERS)
    assert not problems(b, "the level form", "#level-form")
    b.js("document.querySelector('#level-form input[value=new][name=knows]').click(); document.querySelector('#level-save').click()")
    b.wait("L.course && L.course.knows.value === 'new' && document.querySelector('#level-change')")
    assert "New to Rust" in b.js("document.querySelector('#learn').textContent")
    assert b.js("L.course.next.id").startswith("rust"), "somebody new to Rust starts with the module on Rust"
    b.js("api('POST', '/api/learn/level', { knows: 'used' }).then(() => 1)")
    assert not b.js("api('GET', '/api/learn').then((c) => c.next.id)").startswith("rust")


def test_a_mock_round_offers_a_language_only_where_there_is_one(site, chrome, speak):
    b = chrome
    speak("cpp")
    b.goto(f"{site}/#mock")
    b.wait("document.querySelector('#mk-lang')")
    choose = "(() => { const t = document.querySelector('#mk-track'); t.value = %r; t.onchange(); const l = document.querySelector('#mk-lang'); return [l.disabled, l.value]; })()"
    ids = b.js("[...document.querySelector('#mk-track').options].map((x) => x.value)")
    tracks = {t["id"]: t["languages"] for t in b.js("S.list.tracks")}
    for t in ids:
        if t in tracks:
            assert b.js(choose % t) == ([False, "cpp"] if tracks[t] else [True, "python"]), t
    assert not b.take_errors()


@pytest.mark.parametrize("lang", ["python", "cpp", "rust"])
def test_today_suggests_algorithms_in_the_language_in_use(site, chrome, speak, lang):
    speak(lang)
    algo = chrome.js("api('GET', '/api/today').then((t) => t.algo)")
    ends = "" if lang == "python" else f"@{lang}"
    assert algo and all(x["id"].endswith(ends) and ("@" in x["id"]) == bool(ends) for x in algo), algo


# ----------------------------------------------------------------------------- reading in your own language


def test_guides_and_sheets_show_the_templates_in_the_language_in_use(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    speak("cpp")
    open_exercise(b, site, "alg15@cpp")
    b.js("document.querySelector('[data-ptab=guide]').click()")
    b.wait("document.querySelector('#guide .codetabs')")
    shown = """(sel) => [...document.querySelectorAll(sel + ' .codetabs')].map((t) => ({
      on: [...t.querySelectorAll('.codetabs-bar .active')].map((x) => x.textContent),
      code: [...t.querySelectorAll('pre')].filter((p) => p.checkVisibility()).map((p) => p.textContent),
    }))"""
    guide = b.js(f"({shown})('#guide')")
    assert guide and all(t["on"] == ["C++"] and len(t["code"]) == 1 for t in guide), guide
    assert not any("def " in t["code"][0] for t in guide), guide

    # one click changes every template on the page, and the choice is kept for the next one
    b.js("[...document.querySelectorAll('#guide .codetabs-bar button')].find((x) => x.textContent === 'Python').click()")
    assert all(t["on"] == ["Python"] for t in b.js(f"({shown})('#guide')"))
    speak("rust")
    b.goto(f"{site}/#cheatsheets")
    b.wait("document.querySelector('.cheat-nav button')")
    b.js("[...document.querySelectorAll('.cheat-nav button')].find((x) => /algorithm/i.test(x.textContent)).click()")
    b.wait("document.querySelector('.cheat-body .codetabs')")
    sheet = b.js(f"({shown})('.cheat-body')")
    assert len(sheet) > 12 and all(t["on"] == ["Rust"] for t in sheet), [t["on"] for t in sheet][:3]
    assert not b.take_errors()


def test_a_lesson_offers_its_programs_in_the_language_in_use(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    speak("rust")
    open_lesson(b, site, "hash1")  # its companion repeats a prediction
    offered = "[...document.querySelectorAll('.lblock details.native')].map((d) => [d.closest('.lblock').className.match(/k-(\\w+)/)[1], d.querySelector('summary').textContent, d.open])"
    assert b.js(offered) == [["predict", "The same program in Rust", False]]
    assert b.js("(() => { const d = document.querySelector('details.native'); d.open = true; return d.textContent; })()").count("fn main()") == 1
    b.wait("document.querySelector('details.native .native-go').hidden", 5)  # running it would answer the question
    open_lesson(b, site, "win1")  # its companion repeats a trace
    assert b.js(offered) == [["trace", "The same program in Rust", False]]
    b.js("document.querySelector('details.native').open = true")
    b.wait("!document.querySelector('details.native .native-go').hidden", 5)
    b.js("document.querySelector('.native-go').click()")
    b.wait(
        """(() => {
          const run = [...document.querySelectorAll('.lblock.k-run')].find((n) => /Rust/.test(n.querySelector('.lb-kind').textContent));
          const r = run.getBoundingClientRect();
          return r.top >= 0 && r.top < innerHeight;
        })()""",
        5,
    )
    speak("python")
    open_lesson(b, site, "win1")
    assert b.js(offered) == []
    assert not b.take_errors()


def test_hints_name_the_tools_of_the_language():
    exercises = {e.id: e for e in load_catalog()[0]}
    hint = {k: exercises["alg47"].in_lang(k).hints()[2] for k in LANGS}
    assert "heapq.heapreplace" in hint["python"] and "greater<>" in hint["cpp"] and "Reverse(x)" in hint["rust"]
    assert "Python's\nrecursion limit" not in exercises["alg44"].in_lang("rust").docstring()
    assert "Python's recursion limit, and" in exercises["alg44"].docstring()
    foreign = re.compile(r"heapq|bisect_|defaultdict|nonlocal|TypeError|\bord\(|str\.join|''\.join|\.append\(path\.copy|Python|\[-1\]\[-1\]|\{\{|\}\}| :: ")
    wrong = [
        f"{e.id}@{k}: {found[0]!r} in a hint"
        for e in exercises.values()
        if e.track == "01_algorithms"
        for k in ("cpp", "rust")
        for h in e.in_lang(k).hints()
        if (found := foreign.search(h))
    ]
    assert not wrong, "\n".join(wrong)


def test_wording_is_well_formed():
    """`{{Python :: C++ :: Rust}}` in statements and hints: two or three parts, never nested, never half open."""
    for e in load_catalog()[0]:
        text = "\n".join([ast.get_docstring(ast.parse(e.python_source())) or "", *e._strings("HINTS")])
        forms = langs.WORDING.findall(text)
        assert all(len(f.split(" :: ")) in (2, 3) for f in forms), f"{e.id}: {forms}"
        for k in LANGS:
            assert not re.search(r"\{\{[^{}]* :: ", langs.choose(text, k)), f"{e.id}: a form is left over in {k}"


# ----------------------------------------------------------------------------- errors and failures


def answer(b, site, ex_id, code):
    """Type an answer into the editor and run the tests."""
    open_exercise(b, site, ex_id)
    b.js(f"S.editor.setValue({json.dumps(code)}); runTests()")
    b.wait("!S.busy && !document.querySelector('#results .running')", 90)


MARKS = "S.marks.map((m) => [S.editor.getLineNumber(m.handle) + 1, m.widget.node.textContent])"
BROKEN = {
    "alg01": ("def two_sum(nums, target):\n    return nums[\n", [2, "'[' was never closed"]),
    "alg01@cpp": ('#include "gym.hpp"\nvector<int> two_sum(const vector<int>& nums, int target) {\n    int y = 3\n    return {y, 0};\n}\n', [3, "expected ';' at end of declaration"]),
    "alg01@rust": ("pub fn two_sum(nums: &[i32], target: i32) -> Vec<usize> {\n    let y = 3;\n    zz\n}\n", [3, "cannot find value `zz` in this scope"]),
}


@pytest.mark.parametrize("ex_id", BROKEN)
def test_an_error_is_marked_at_its_line(site, chrome, speak, ex_id):
    b = chrome
    b.view(1440, 900, "light")
    code, (line, text) = BROKEN[ex_id]
    answer(b, site, ex_id, code)
    marks = b.js(MARKS)
    assert marks[0][0] == line and text in marks[0][1], marks
    b.js("S.editor.setCursor(0, 0); document.querySelector('#results .goto').click()")
    assert b.js("S.editor.getCursor().line + 1") == line and b.js("S.editor.hasFocus()")
    b.js(f"S.editor.replaceRange(' ', {{ line: 0, ch: 0 }})")
    assert b.js(MARKS), "another line was changed: the message still holds"
    b.js(f"S.editor.replaceRange(' ', {{ line: {line - 1}, ch: 0 }})")
    assert not [m for m in b.js(MARKS) if m[0] == line], "the line was changed"
    b.js("S.dirty = false")
    assert not b.take_errors()


@pytest.mark.parametrize(
    ("ex_id", "code", "call", "typed"),
    [
        ("alg01", "def two_sum(nums, target):\n    return [1, 0]\n", "two_sum([2, 7, 11, 15], 9)", "two_sum([2, 7, 11, 15], 9)"),
        ("alg01@cpp", '#include "gym.hpp"\nvector<int> two_sum(const vector<int>& nums, int target) { return {1, 0}; }\n', "two_sum({2, 7, 11, 15}, 9)", "two_sum({2, 7, 11, 15}, 9)"),
        ("alg01@rust", "pub fn two_sum(nums: &[i32], target: i32) -> Vec<usize> { vec![1, 0] }\n", "two_sum(vec![2, 7, 11, 15], 9)", "two_sum(vec![2, 7, 11, 15], 9)"),
    ],
)
def test_a_failed_call_can_be_tried(site, chrome, speak, ex_id, code, call, typed):
    b = chrome
    b.view(1440, 900, "light")
    answer(b, site, ex_id, code)
    shown = b.js("[...document.querySelectorAll('#results .failed-call')][0].innerText.split('\\n').map((x) => x.trim()).filter(Boolean)")
    result = "{1, 0}" if ex_id.endswith("cpp") else "vec![1, 0]" if ex_id.endswith("rust") else "[1, 0]"
    assert shown == ["Call", call, "Returned", result], shown
    b.js("document.querySelector('#results .to-try').click()")
    assert b.js("document.querySelector('#try-expr').value") == typed and not b.js("document.querySelector('#try').hidden")
    b.js("runTry()")
    b.wait("!S.trying && document.querySelector('#try-log .try-val')", 60)
    assert b.js("document.querySelector('#try-log .try-val').textContent") == "[1, 0]"
    assert not b.take_errors()


def test_lines_are_commented_out_and_back_in(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    for ex_id, sign in (("alg01", "#"), ("alg01@cpp", "//")):
        open_exercise(b, site, ex_id)
        toggle = "S.editor.setSelection({ line: 0, ch: 0 }, { line: 3, ch: 0 }); S.editor.options.extraKeys['Cmd-/'](S.editor); S.editor.getValue()"
        text = "if a:\n\n    b()\nc()\n"
        b.js(f"S.editor.setValue({json.dumps(text)})")
        assert b.js(toggle) == f"{sign} if a:\n\n{sign}     b()\nc()\n"
        assert b.js(toggle) == text
        b.js("S.dirty = false")
    assert not b.take_errors()


# ----------------------------------------------------------------------------- your own code, takeaways, lessons at the side


def solution(ex_id):
    base, _, lang = ex_id.partition("@")
    ex = next(e for e in load_catalog()[0] if e.id == base)
    return (ex.in_lang(lang) if lang else ex).solution_source()


def ask(b, method, path, body=None):
    """A call to the server from the page: its reply, or {"refused": message}."""
    return b.js(f"api({method!r}, {path!r}, {json.dumps(body)} ?? undefined).catch((e) => ({{ refused: e.message }}))")


def test_a_pass_leads_to_the_next_language_and_comes_back_as_a_redo(site, chrome, speak):
    b, code = chrome, solution("alg08")
    b.view(1440, 900, "light")
    speak("python")
    open_exercise(b, site, "alg08")
    assert b.js("document.querySelector('[data-ptab=mine]').hidden"), "nothing to show yet"
    answer(b, site, "alg08", code)
    offered = b.js("[...document.querySelectorAll('[data-next-lang]')].map((x) => x.textContent)")
    assert offered == [LANGS[k].name for k in ("cpp", "rust")]
    b.js("""(() => { const f = document.querySelector('#results form.takeaway'); f.querySelector('input').value = '  count, then   sort by count ';
      f.requestSubmit(); })()""")
    b.wait("document.querySelector('#results .takeaway [role=status]').textContent.includes('kept')")

    b.js("document.querySelector('[data-next-lang=cpp]').click()")
    b.wait("S.detail.id === 'alg08@cpp' && document.querySelector('#mine .mine-item pre')")
    assert b.js("!document.querySelector('#ptab-mine').hidden && S.lang") == "cpp"
    assert b.js("document.querySelector('#mine .mine-item[open] pre').textContent").strip() in code, "your Python answer, beside the C++ stub"
    assert not ask(b, "GET", "/api/exercise/alg08@cpp")["solution_seen"], "another language is free to look at"
    b.js(HELPERS)
    bad = problems(b, "My code", "#panel")
    b.view(390, 800, "dark")
    bad += problems(b, "My code, dark, phone", "#panel")
    assert not bad, "\n".join(bad)

    # a redo in Python: the earlier answer is there, but it counts as a look at the solution
    b.view(1440, 900, "light")
    speak("python")
    ask(b, "POST", "/api/exercise/alg08/reset", {})
    entries = ask(b, "GET", "/api/exercise/alg08/mine")["entries"]
    assert [(e["kind"], e["lang"], e["passed"], e["peek"], e["code"]) for e in entries] == [("attempt", "python", True, True, None)]
    b.goto(f"{site}/#today")
    open_exercise(b, site, "alg08")
    b.js("setPanelTab('mine')")
    b.wait("document.querySelector('#mine .mine-item button')")
    b.js("document.querySelector('#mine .mine-item').open = true; document.querySelector('#mine .mine-item button').click()")
    b.wait("document.querySelector('#confirm').open")
    assert not ask(b, "GET", "/api/exercise/alg08")["solution_seen"]
    b.js("document.querySelector('#confirm-ok').click()")
    b.wait("document.querySelector('#mine .mine-item pre')")
    assert ask(b, "GET", "/api/exercise/alg08")["solution_seen"]

    answer(b, site, "alg08", code + "\n")
    assert b.js("document.querySelector('#results .takeaway input').value") == "count, then sort by count"
    b.goto(f"{site}/#today")
    b.wait("document.querySelector('#today form.takeaway')")
    assert "count, then sort by count" in b.js("[...document.querySelectorAll('#today .takeaway input')].map((x) => x.value)")
    assert not b.take_errors()


def test_the_lessons_at_the_side_follow_the_language(site, chrome, speak):
    b = chrome
    b.view(1440, 900, "light")
    open_lesson(b, site, "hash1")
    names = "[...document.querySelectorAll('#tree summary')].map((x) => x.firstChild.textContent)"
    b.wait("document.querySelector('#tree .outline')")
    assert "How Rust runs your code" not in b.js(names)
    b.js("setLanguage('rust')")
    b.wait("S.lang === 'rust' && document.querySelector('#tree .outline') && document.querySelector('.lesson-body .lblock')")
    assert "How Rust runs your code" in b.js(names)


def test_another_problem_opens_on_its_statement(site, chrome, speak):
    b = chrome
    speak("python")
    for ex_id in ("alg11", "alg12"):
        answer(b, site, ex_id, solution(ex_id))
    open_exercise(b, site, "alg11@cpp")
    b.js("setPanelTab('mine')")
    assert b.js("S.panelTab") == "mine"
    b.js("location.hash = '#alg12@cpp'")  # without loading the page again
    b.wait("S.detail && S.detail.id === 'alg12@cpp'")
    assert b.js("[S.detail.mine, S.panelTab, document.querySelector('#ptab-problem').hidden]") == [1, "problem", False]


def test_a_solved_answer_that_was_edited_is_still_a_peek(site, chrome, speak):
    b, code = chrome, solution("alg10")
    speak("python")
    answer(b, site, "alg10", code)
    b.js(f"S.editor.setValue({json.dumps(code + chr(10) + '# a thought')}); save(true)")
    ask(b, "POST", "/api/exercise/alg10/reset", {})
    (entry,) = ask(b, "GET", "/api/exercise/alg10/mine")["entries"]
    assert entry["peek"] and entry["code"] is None and not entry["passed"], entry


def test_attempts_that_did_not_pass_are_no_secret(site, chrome, speak):
    b = chrome
    speak("python")
    answer(b, site, "alg09", "def anything():\n    return 1\n")
    ask(b, "POST", "/api/exercise/alg09/reset", {})
    (entry,) = ask(b, "GET", "/api/exercise/alg09/mine")["entries"]
    assert not entry["passed"] and not entry["peek"] and "def anything" in entry["code"]
    assert "no such attempt" in ask(b, "POST", "/api/exercise/alg09/mine", {"key": "alg09/../../state.json"})["refused"]
    assert "at most" in ask(b, "PUT", "/api/exercise/alg09/takeaway", {"text": "x" * 301})["refused"]
    round_ = ask(b, "POST", "/api/mock/start", {"track": "01_algorithms", "n": 1})
    try:
        ex_id = round_["mock"]["items"][0]["id"]
        assert "locked" in ask(b, "GET", f"/api/exercise/{ex_id}/mine")["refused"]
        assert ask(b, "GET", f"/api/exercise/{ex_id}")["mine"] == 0
    finally:
        ask(b, "POST", "/api/mock/end", {"abandon": True})


def test_progress_shows_the_patterns_by_language(site, chrome, speak):
    b = chrome
    for width, scheme in ((1280, "light"), (390, "dark")):
        b.view(width, 900, scheme)
        b.goto(f"{site}/#today")
        speak("rust")
        b.goto(f"{site}/#progress")
        b.wait("document.querySelector('#progress table.patterns')")
        heads = b.js("[...document.querySelectorAll('table.patterns thead th')].map((x) => x.textContent)")
        assert heads[0] == "Pattern" and heads[-1] == "Rust" and "C++" not in heads or heads == ["Pattern", "Python", "C++", "Rust"]
        assert b.js("document.querySelectorAll('table.patterns tbody tr').length") == 13
        b.js(HELPERS)
        assert not problems(b, f"progress at {width}", "#progress")


def test_the_lessons_stand_at_the_side(site, chrome, speak):
    b = chrome
    b.view(1440, 900, "light")
    open_lesson(b, site, "hash1")
    b.wait("document.querySelector('#tree .outline')")
    assert b.js("document.querySelector('#side-mode [aria-pressed=true]').dataset.mode") == "lessons"
    heads = "[...document.querySelectorAll(%r)].map((x) => x.textContent)"
    assert b.js(heads % "#tree .outline .ol-head") == b.js(heads % ".lesson-body .lesson-md h2, .lesson-body .lesson-md h3")
    icons = "[...document.querySelectorAll('#tree .outline .ol-q .icon')].map((x) => x.textContent)"
    before = b.js(icons)
    b.js("document.querySelector('.lblock.k-quiz .option').click()")
    b.wait("document.querySelector('.lblock.k-quiz .opt-feedback:not([hidden])')")
    after = b.js(icons)
    assert before != after and sum(x != y for x, y in zip(before, after)) == 1, (before, after)
    b.js("[...document.querySelectorAll('#tree .outline .ol-head')].at(-1).click()")
    b.wait("document.querySelector('#view-learn').scrollTop > 200")
    b.js("(() => { const f = document.querySelector('#filter'); f.value = 'complement seen'; f.dispatchEvent(new Event('input')); })()")
    assert "No match" in b.js("document.querySelector('#tree').textContent"), "every word has to fit"
    b.js("(() => { const f = document.querySelector('#filter'); f.value = 'seen'; f.dispatchEvent(new Event('input')); })()")
    assert "Have I seen this before?" in b.js("[...document.querySelectorAll('#tree .item .t')].map((x) => x.textContent)")
    b.js(HELPERS)
    assert not problems(b, "the lessons at the side", "#sidebar")
    b.js("document.querySelector('#side-mode [data-mode=exercises]').click()")
    assert b.js("document.querySelectorAll('#tree .item .id').length") > 200
    open_exercise(b, site, "np01")
    assert b.js("document.querySelector('#side-mode [aria-pressed=true]').dataset.mode") == "exercises"


def test_flashcards_about_a_language_are_for_its_learners(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    files = "api('GET', '/api/quiz/banks').then((r) => r.banks.map((x) => x.file))"
    speak("rust")
    assert "12_rust" in b.js(files)
    b.goto(f"{site}/#quiz")
    b.wait("document.querySelector('#qz-topic option[value=\"12_rust\"]')")
    b.js("(() => { const t = document.querySelector('#qz-topic'); t.value = '12_rust'; t.onchange(); })()")
    b.wait("S.quiz.card && S.quiz.card.file === '12_rust' && document.querySelector('.qcard pre code')")
    assert "fn main" in b.js("document.querySelector('.qcard pre').textContent")
    assert b.js("document.querySelector('.qcard .a')") is None, "the answer waits"
    b.js(HELPERS)
    assert not problems(b, "a card with a program", "#quiz")
    b.js("S.quiz.topic = ''; S.quiz.card = null")


# ----------------------------------------------------------------------------- found by the review of the whole change


def test_a_redo_in_another_language_is_not_spoiled_either(site, chrome, speak):
    """An answer in C++ is free to look at from Python, but not while C++ itself waits to be written again."""
    b = chrome
    speak("cpp")
    answer(b, site, "alg14@cpp", solution("alg14@cpp"))
    (entry,) = ask(b, "GET", "/api/exercise/alg14/mine")["entries"]
    assert (entry["lang"], entry["peek"]) == ("cpp", False) and entry["code"]
    ask(b, "POST", "/api/exercise/alg14@cpp/reset", {})
    (entry,) = ask(b, "GET", "/api/exercise/alg14/mine")["entries"]
    assert entry["peek"] and entry["code"] is None
    assert "max_profit" in ask(b, "POST", "/api/exercise/alg14/mine", {"key": entry["key"]})["code"]
    seen = [ask(b, "GET", f"/api/exercise/{i}")["solution_seen"] for i in ("alg14", "alg14@cpp")]
    assert seen == [False, True], "it counts for the language that is redone"


def test_a_takeaway_is_locked_in_a_mock_round(site, chrome, speak):
    b = chrome
    speak("python")
    ids = [e.id for e in load_catalog()[0] if e.track == "00_python_warmups"]
    for ex_id in ids:
        ask(b, "PUT", f"/api/exercise/{ex_id}/takeaway", {"text": "the trick"})
    b.js("api('PUT', '/api/exercise/py02/code', { code: %s }).then(() => api('POST', '/api/exercise/py02/test'))" % json.dumps(solution("py02")))
    assert "the trick" in json.dumps(ask(b, "GET", "/api/today")["close"])
    round_ = ask(b, "POST", "/api/mock/start", {"track": "00_python_warmups", "difficulty": "any", "n": 3})
    try:
        for item in round_["mock"]["items"]:
            assert "locked" in ask(b, "PUT", f"/api/exercise/{item['id']}/takeaway", {"text": "x"})["refused"]
            assert not [x for x in ask(b, "GET", "/api/today")["close"] if x["id"] == item["id"] and x["takeaway"]]
    finally:
        ask(b, "POST", "/api/mock/end", {"abandon": True})


def test_a_draft_in_one_language_survives_a_look_at_another(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    speak("rust")
    open_lesson(b, site, "hash1")
    program = "[...document.querySelectorAll('.lesson-body .k-run .CodeMirror')].at(-1).CodeMirror"
    b.js(f"{program}.setValue('fn main() {{ /* mine */ }}')")
    for lang, sign in (("cpp", "int main"), ("rust", "/* mine */")):
        b.js(f"setLanguage('{lang}')")
        b.wait(f"S.lang === '{lang}' && document.querySelector('.lesson-body .k-run .CodeMirror') && {program}.getValue().includes({json.dumps(sign)})")


def test_the_flashcards_leave_a_bank_that_is_gone(site, chrome, speak):
    b = chrome
    speak("rust")
    b.goto(f"{site}/#quiz")
    b.wait("document.querySelector('#qz-topic option[value=\"12_rust\"]')")
    b.js("(() => { const t = document.querySelector('#qz-topic'); t.value = '12_rust'; t.onchange(); })()")
    b.wait("S.quiz.card && S.quiz.card.file === '12_rust'")
    b.js("api('GET', '/api/quiz/banks').then(() => setLanguage('cpp'))")
    b.wait("S.lang === 'cpp' && S.quiz.card && S.quiz.topic === ''")
    kept = b.js("api('GET', '/api/quiz/banks').then((r) => r.banks.map((x) => x.file))")
    assert "12_rust" not in kept and b.js("S.quiz.card.file") in kept


def test_a_cheat_sheet_and_a_filter_do_not_follow_you(site, chrome, speak):
    b = chrome
    b.view(1440, 900, "light")
    open_exercise(b, site, "np01")
    b.js("(() => { const f = document.querySelector('#filter'); f.value = 'np0'; f.dispatchEvent(new Event('input')); })()")
    b.js("location.hash = '#learn/hash1'")
    b.wait("document.querySelector('.lesson-body .lblock') && document.querySelector('#tree .outline')")
    assert b.js("document.querySelector('#filter').value") == ""
    b.js("focusCheat()")
    b.wait("S.side && !document.querySelector('#ptab-cheat').hidden")
    b.js("location.hash = '#np02'")
    b.wait("S.detail && S.detail.id === 'np02'")
    assert b.js("[S.panelTab, document.querySelector('#ptab-problem').hidden, document.querySelector('#filter').value]") == ["problem", False, "np0"]


def test_the_example_and_strings_as_the_language_writes_them(site, chrome, speak):
    b = chrome
    native = "nativeCall(%s, %s)"
    python = """f(['abc', 'a', "it's", 'say "hi"'], True)"""
    assert b.js(native % (json.dumps(python), "'cpp'")) == """f({"abc", 'a', "it's", "say \\"hi\\""}, true)"""
    assert b.js(native % (json.dumps(python), "'rust'")) == """f(vec!["abc", 'a', "it's", "say \\"hi\\""], true)"""
    open_exercise(b, site, "alg54")
    example = b.js("document.querySelector('#try-expr').value")
    assert example.startswith('num_islands([list("11000"),') and example.endswith('list("00011")])') and b.js("document.querySelector('#try-expr').rows") == 4


# ----------------------------------------------------------------------------- what the gym gives: gym.hpp and `use gym::*;`


def test_what_the_gym_gives_is_what_is_compiled():
    """The view is cut from the real files, and what its text promises compiles (or, for Rust, does not)."""
    from gymlib import given
    from gymlib.bridge import build, program

    cpp, rust = ({**v, "code": "\n".join(p["code"] for p in v["parts"])} for v in map(given.view, ("cpp", "rust")))
    whole = (given.ROOT / cpp["path"]).read_text()
    assert re.findall(r"^#include .*", cpp["code"], re.M) == re.findall(r"^#include .*", whole, re.M)
    assert re.findall(r"^struct (\w+)", cpp["code"], re.M) == ["ListNode", "TreeNode", "GraphNode", "NotImplemented"] == re.findall(r"^struct (\w+)", whole, re.M)
    assert "string show(const T& x);" in cpp["code"] and "ostringstream out" not in cpp["code"]
    assert re.findall(r"^pub struct (\w+)", rust["code"], re.M) == ["ListNode", "TreeNode", "SharedNode", "GraphNode"]
    assert "bridge" not in rust["code"] and "bridge" not in cpp["code"]

    if not program_problem("cpp"):
        r = program.run("#include <ranges>\nint main() { vector<int> v{2, 1}; ranges::sort(v); std::vector<ListNode*> w; cout << show(v) << show(w) << endl; }", "cpp", 20)
        assert r["stdout"] == "[1, 2][]\n", r
    if not program_problem("rust"):
        imports = re.search(r"```rust\n(.*?)```", rust["text"], re.S)[1]
        always = "let a: Option<Box<i32>> = Some(Box::new(1)); let r: Result<Vec<String>, i32> = Ok(vec![String::from(\"x\")]); println!(\"{:?} {:?}\", a, r);"
        given_types = "let n = ListNode::new(1); let t = TreeNode::new(2); let g = GraphNode::new(3); let s = SharedNode { val: 4, next: None }; println!(\"{:?} {:?} {:?} {:?}\", n, t, g, s);"
        used = "let _: (HashMap<i32, i32>, HashSet<i32>, VecDeque<i32>, BinaryHeap<Reverse<i32>>, BTreeMap<i32, i32>, Option<Rc<RefCell<i32>>>) = Default::default();"
        r = program.run(f"use gym::*;\n{imports}\nfn main() {{ {always} {given_types} {used} }}", "rust", 20)
        assert r["ok"] and r["stdout"].startswith("Some(1) Ok([\"x\"])\nListNode"), r
        with pytest.raises(build.CompileError, match="use std::collections::HashMap"):  # the compiler suggests the line, as the text says
            build.program("use gym::*;\nfn main() { let m: HashMap<i32, i32> = HashMap::new(); println!(\"{:?}\", m); }\n", "rust")


def program_problem(lang):
    try:
        langs.compiler(lang)
    except langs.ToolchainError as exc:
        return str(exc)
    return None


SHOWN = "document.querySelector('#given').open && document.querySelector('#given-code').textContent"


@pytest.mark.parametrize(("lang", "ex_id", "sign", "absent"), [("cpp", "alg31@cpp", "struct ListNode {", "#include"), ("rust", "alg31@rust", "pub struct ListNode {", "#include")])
def test_an_exercise_links_to_what_the_gym_gives(site, chrome, speak, lang, ex_id, sign, absent):
    b = chrome
    speak(lang)
    for width in (1280, 390):
        b.view(width, 844, "light" if width > 400 else "dark")
        open_exercise(b, site, ex_id)
        b.js("document.querySelector('#given-link [data-given]').click()")
        b.wait(SHOWN)
        code = b.js(SHOWN)
        assert sign in code and absent not in code.split("Headers")[0]
        assert b.js("[document.activeElement.id, document.querySelector('#given').scrollTop]") == ["given-title", 0]
        assert b.js("document.querySelector('#given').scrollWidth <= document.querySelector('#given').clientWidth + 1"), width
        assert not problems(b, f"{lang} at {width}", "#given")
        b.js("document.querySelector('#given menu button').click()")
        assert not b.js("document.querySelector('#given').open")
    open_exercise(b, site, "alg31")
    assert b.js("document.querySelector('#given-link').hidden"), "Python needs none of this"


def test_a_mock_round_does_not_lock_what_the_gym_gives(site, chrome, speak):
    b = chrome
    speak("cpp")
    ask(b, "POST", "/api/mock/start", {"track": "01_algorithms", "difficulty": "any", "n": 1, "lang": "cpp"})
    try:
        assert "struct TreeNode" in ask(b, "GET", "/api/given/cpp")["parts"][0]["code"]
        assert "refused" in ask(b, "GET", "/api/given/python") and "refused" in ask(b, "GET", "/api/given/x")
    finally:
        ask(b, "POST", "/api/mock/end", {"abandon": True})


def test_a_lesson_links_to_what_the_gym_gives(site, chrome, speak):
    b = chrome
    b.view(1280, 900, "light")
    speak("cpp")
    open_lesson(b, site, "cpp1")
    b.wait("document.querySelector('.lesson-body .k-run [data-given=cpp]') && document.querySelector('.lesson-body .md button.given[data-given=cpp] code')")
    b.js("document.querySelector('.lesson-body .md button.given').click()")
    b.wait(SHOWN)
    assert "using namespace std;" in b.js(SHOWN)
    b.js("document.querySelector('#given').close()")
    assert b.js("document.querySelectorAll('.lesson-body pre button').length") == 0
    speak("rust")
    open_lesson(b, site, "rust4")
    b.wait("document.querySelector('.lesson-body .k-run [data-given=rust]')")
    open_lesson(b, site, "rust1")
    b.wait("document.querySelector('.lesson-body .k-run')")
    assert not b.js("document.querySelector('.lesson-body .k-run [data-given]')"), "these programs use nothing of the gym"
