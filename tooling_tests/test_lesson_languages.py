"""The course for learners who use C++ or Rust: whole programs (gymlib/bridge/program.py), companion files, modules that
belong to a language, and what `selfcheck` finds wrong with them.

The flow runs on a small made-up course in a throwaway copy of the repo. A language whose compiler is not installed is
skipped.  Run:  .venv/bin/python -m pytest tooling_tests/test_lesson_languages.py -q
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

import pytest

from gymlib import langs
from gymlib import lessons as ls
from gymlib.bridge import program
from gymlib.catalog import LANGS, load_catalog
from gymlib.runner import run_snippet
from tooling_tests.test_languages import COMPILED, _installed
from tooling_tests.test_learn import DEMO_FILES, answer, call, ok, start_gym

both = pytest.mark.skipif(not all(_installed(k) for k in langs.COMPILED), reason="needs a C++ and a Rust compiler")

# ----------------------------------------------------------------------------- whole programs

PROGRAMS = {
    "fine": ('int main() { cout << show(map<int, vector<string>>{{1, {"a", "b"}}}) << "\\n"; }', 'fn main() { println!("{:?}", vec![Some(1), None]); }'),
    "does not compile": ('int main() {\n    int x = "a";\n}', 'fn main() {\n    let x: i32 = "a";\n}'),
    "index": ("int main() {\n    vector<int> v{1, 2};\n    int i = 5;\n    cout << v[i];\n}", "fn main() {\n    let v = vec![1, 2];\n    println!(\"{}\", v[v.len()]);\n}"),
    "overflow": ("int main() {\n    int x = INT_MAX;\n    x += 1;\n    cout << x;\n}", "fn main() {\n    let mut x = i32::MAX;\n    x += std::env::args().count() as i32;\n    println!(\"{x}\");\n}"),
    "endless loop": ("int main() { volatile int x = 0; while (true) x = x ^ 1; }", "fn main() { let mut x = 0u32; loop { x = std::hint::black_box(x ^ 1); } }"),
    "endless output": ("int main() { while (true) cout << 1234567890; }", 'fn main() { loop { print!("1234567890"); } }'),
}
EXPECTED = {
    "does not compile": r"program\.(cpp|rs):2:\d+",
    "index": r"out of range|out of bounds|index out of|overflow",
    "overflow": r"overflow",
    "endless output": r"prints more than anybody can read",
}


@pytest.mark.parametrize("what", PROGRAMS)
@pytest.mark.parametrize("lang", COMPILED)
def test_a_whole_program_is_run_and_explained(lang, what):
    limit = 3 if what == "endless loop" else 30  # macOS checks a new program at its first start: slow on a busy computer
    ran = run_snippet(PROGRAMS[what][lang == "rust"], limit, lang=lang)
    if what == "fine":
        assert ran["ok"] and ran["stdout"] == ('{1: ["a", "b"]}\n' if lang == "cpp" else "[Some(1), None]\n"), ran
        return
    assert not ran["ok"] and ran["timed_out"] is (what == "endless loop"), {**ran, "stdout": ran["stdout"][:200]}
    assert len(ran["stdout"]) <= 20_000
    assert re.search(EXPECTED.get(what, ""), ran["error"]), ran["error"][:500]
    assert "/.gym/" not in ran["error"] and "build/lessons" not in ran["error"], "the path of the built program is no help to a learner"


@both
def test_first_programs_at_the_same_time(tmp_path):
    """On a new computer the shared part is built by whoever comes first, also when several programs start at once."""
    code = (
        "from concurrent.futures import ThreadPoolExecutor\n"
        "from gymlib.runner import run_snippet\n"
        "cpp, rust = 'int main() { cout << %d; }', 'use gym::*; fn main() { let _x: Option<Box<ListNode>> = None; print!(\"%d\"); }'\n"
        "with ThreadPoolExecutor(6) as pool:\n"
        "    ran = list(pool.map(lambda i: run_snippet((rust if i % 2 else cpp) % i, 20, lang='rust' if i % 2 else 'cpp'), range(6)))\n"
        "print([r['stdout'] or r['error'] for r in ran])\n"
    )
    env = dict(os.environ, GYM_BUILD_DIR=str(tmp_path / "build"))
    out = subprocess.run([sys.executable, "-c", code], cwd=ls.ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert out.stdout.strip() == str([str(i) for i in range(6)]), out.stdout[-1500:] + out.stderr[-1500:]


@pytest.mark.parametrize(
    "lang, code, info, wrong",
    [
        ("cpp", "int twice(int x) { return 2 * x; }", [], None),
        ("cpp", "vector<int> v{1};\nv.push_back(2);", [], None),
        ("cpp", "v.push_back(2);", [], "does not compile"),
        ("cpp", "v.push_back(2);", ["part"], None),
        ("cpp", "const int x = 1;\nx = 2;", ["fails"], None),
        ("cpp", "int x = 1;\nx = 2;", ["fails"], "it compiles, but"),
        ("rust", "pub fn twice(x: i32) -> i32 { 2 * x }", [], None),
        ("rust", "let v = vec![1];\nlet w = v;\nprintln!(\"{v:?} {w:?}\");", ["fails", "E0382"], None),
        ("rust", "let v = vec![1];\nlet w = v;\nprintln!(\"{v:?} {w:?}\");", ["fails", "E0502"], "not with E0502"),
        ("rust", "let v = vec![1];\nlet w = v;\nprintln!(\"{v:?} {w:?}\");", [], "does not compile"),
    ],
)
def test_code_in_the_text_is_compiled(lang, code, info, wrong):
    if not _installed(lang):
        pytest.skip(f"no compiler for {lang}")
    found = program.fence_problem(code, lang, info)
    assert (found is None) if wrong is None else (found and wrong in found), found


def test_outputs_are_compared_across_languages():
    same = [("True False", "true false"), ("None", "nullopt"), ("None", "nullptr"), ("7", "Some(7)"), ("['a', 'b']", '["a", "b"]')]
    for python, other in same:
        assert ls.language_free(python) == ls.language_free(other), (python, other)
    assert ls.language_free("[1, 2]") != ls.language_free("[2, 1]")


# ----------------------------------------------------------------------------- a made-up course

README = '+++\ntitle = "{title}"\nsummary = "For the tests."\n{extra}\n+++\n\nAn introduction.\n'
LESSON = '+++\nid = "{id}"\ntitle = "Lesson {id}"\nminutes = 5\nrequires = {requires}\nsummary = "s"\n+++\n\nSome teaching.\n\n{body}'
QUIZ = "::: quiz\nThe question of {id}\n\n- [x] right :: Yes.\n- [ ] wrong :: No.\n:::\n\n"
CPP_BLOCKS = """::: predict
What does it print?

```cpp
int main() {
    vector<int> a{1, 2}, b = a;
    b.push_back(3);
    cout << boolalpha << (a.size() == 3) << " " << show(b) << "\\n";
}
```

A copy.
:::

::: arrange
Add up.

```cpp
int main() {
    int total = 0;
    for (int x : {1, 2, 3}) total += x;
    cout << total << "\\n";
}
```
:::

```cpp run
int main() { cout << "from C++\\n"; }
```
"""
COMPANION = {
    "cpp": '## In C++\n\nThe same.\n\n```cpp run like=run1\nint main() { cout << "ran " << 6 * 7 << "\\n"; }\n```\n',
    "rust": '## In Rust\n\nThe same.\n\n```rust run like=run1\nfn main() { println!("ran {}", 6 * 7); }\n```\n',
}
FILES = {
    **DEMO_FILES,
    "learn/00_python/README.md": README.format(title="How Python runs", extra='optional_in = ["cpp", "rust"]'),
    "learn/00_python/01_names.md": LESSON.format(id="names1", requires="[]", body=QUIZ.format(id="names1") + "::: predict\n```python\nprint(1)\n```\nOne.\n:::\n"),
    "learn/00_python/placement.md": QUIZ.format(id="the Python placement"),
    "learn/00c_cpp/README.md": README.format(title="How C++ runs", extra='lang = "cpp"'),
    "learn/00c_cpp/01_copies.md": LESSON.format(id="copy1", requires="[]", body=QUIZ.format(id="copy1") + CPP_BLOCKS),
    "learn/00c_cpp/placement.md": QUIZ.format(id="the C++ placement"),
    "learn/01_demo/01_first.cpp.md": COMPANION["cpp"],
    "learn/01_demo/01_first.rust.md": COMPANION["rust"],
}


@pytest.fixture(scope="module")
def gym(tmp_path_factory):
    if not all(_installed(k) for k in langs.COMPILED):
        pytest.skip("needs a C++ and a Rust compiler")
    info, proc = start_gym(tmp_path_factory.mktemp("lang-gym"), FILES)
    yield info
    proc.terminate()
    proc.wait(timeout=10)


def speak(gym, lang):
    ok(gym, "POST", "/api/language", {"lang": lang})
    return ok(gym, "GET", "/api/learn")


def test_the_course_follows_the_language(gym):
    ok(gym, "POST", "/api/learn/level", {"level": "standard"})
    course = speak(gym, "python")
    assert [(m["title"], m["optional"]) for m in course["modules"]] == [("How Python runs", ""), ("Demo module", "")]
    assert course["next"]["id"] == "names1"

    course = speak(gym, "cpp")
    assert [(m["title"], m["optional"]) for m in course["modules"]] == [
        ("How Python runs", "optional when you use C++"), ("How C++ runs", ""), ("Demo module", ""),
    ]
    assert course["next"]["id"] == "copy1", "the module on the language takes the place of the one on Python"

    course = speak(gym, "rust")
    assert [m["title"] for m in course["modules"]] == ["How Python runs", "Demo module"]
    assert course["next"]["id"] == "demo1"
    speak(gym, "python")


def test_the_placement_check_follows_the_language(gym):
    def first_question(lang):
        speak(gym, lang)
        return ok(gym, "POST", "/api/learn/placement/start", {})["items"][0]["block"]["prompt"]

    assert "Python placement" in first_question("python")
    assert "C++ placement" in first_question("cpp")
    speak(gym, "python")


def test_a_companion_is_shown_in_its_language_only(gym):
    def view(lang):
        speak(gym, lang)
        return ok(gym, "POST", "/api/learn/lesson/demo1/open", {})["blocks"]

    shared = view("python")
    assert not any("## In " in b.get("text", "") for b in shared)
    for lang, title in (("cpp", "## In C++"), ("rust", "## In Rust")):
        blocks = view(lang)
        assert len(blocks) == len(shared) + 2 and [b["key"] for b in blocks if b["key"] in {x["key"] for x in shared}] == [b["key"] for b in shared]
        at = next(i for i, b in enumerate(blocks) if title in b.get("text", ""))
        exercise = next(i for i, b in enumerate(blocks) if b["kind"] == "exercise")
        run = blocks[at + 1]
        assert at < exercise and (run["kind"], run["lang"]) == ("run", lang)
        ran = ok(gym, "POST", "/api/learn/run", {"code": run["code"], "lang": run["lang"]})
        assert ran["ok"] and ran["stdout"] == "ran 42\n"
        beside = [b for b in blocks if "native" in b]
        assert [b["code"] for b in beside] == ['print("ran", 6 * 7)'], "offered beside the program that it repeats"
        assert beside[0]["native"] == {"key": run["key"], "lang": lang, "code": run["code"]}
    assert not any("native" in b for b in shared)
    speak(gym, "python")


def test_questions_in_another_language_are_graded(gym):
    speak(gym, "cpp")
    blocks = {b["kind"]: b for b in ok(gym, "POST", "/api/learn/lesson/copy1/open", {})["blocks"]}
    assert blocks["predict"]["lang"] == blocks["arrange"]["lang"] == "cpp"
    assert answer(gym, "copy1", blocks["predict"], answer="true [1, 2, 3]")["correct"] is False
    assert answer(gym, "copy1", blocks["predict"], answer="false [1, 2, 3]")["correct"] is True
    order = [x["i"] for x in blocks["arrange"]["lines"]]
    assert order != sorted(order) and answer(gym, "copy1", blocks["arrange"], order=order)["correct"] is False
    assert answer(gym, "copy1", blocks["arrange"], order=sorted(order))["correct"] is True
    status, data = call(gym, "POST", "/api/learn/run", {"code": "print(1)", "lang": "cobol"})
    assert status == 400 and "cobol" in data["error"]
    speak(gym, "python")


def test_the_command_line_shows_the_companion(gym):
    speak(gym, "rust")
    out = subprocess.run([sys.executable, "gym.py", "learn"], cwd=gym["root"], env=gym["env"], capture_output=True, text=True).stdout
    assert "How Python runs" in out and "optional when you use Rust" in out and "How C++ runs" not in out
    out = subprocess.run([sys.executable, "gym.py", "learn", "demo1"], cwd=gym["root"], env=gym["env"], capture_output=True, text=True, input="").stdout
    assert "In Rust" in out and "In C++" not in out, out[-1500:]
    speak(gym, "python")


def test_selfcheck_finds_what_is_wrong(gym):
    learn = gym["root"] / "learn"

    def selfcheck():
        return subprocess.run([sys.executable, "gym.py", "selfcheck", "learn"], cwd=gym["root"], env=gym["env"], capture_output=True, text=True)

    out = selfcheck()
    assert out.returncode == 0 and "0 problem(s)" in out.stdout, out.stdout[-3000:] + out.stderr
    broken = {
        "01_demo/01_first.cpp.md": '## In C++\n\n```cpp\nint x = "a";\n```\n\n```cpp run like=run1\nint main() { cout << "something else\\n"; }\n```\n',
        "01_demo/01_first.rust.md": "## In Rust\n\nNo program here.\n\n" + QUIZ.format(id="a companion"),
        "01_demo/02_second.cpp.md": COMPANION["cpp"].replace("6 * 7", "nothing"),
        "01_demo/02_second.rust.md": COMPANION["rust"].replace("like=run1", "like=arrange1"),
        "01_demo/07_missing.cpp.md": COMPANION["cpp"],
        "01_demo/08_eight.md": LESSON.format(id="demo8", requires='["copy1"]', body=QUIZ.format(id="demo8") + CPP_BLOCKS),
    }
    kept = {rel: (learn / rel).read_text() for rel in broken if (learn / rel).exists()}
    for rel, text in broken.items():
        (learn / rel).write_text(text)
    try:
        out = selfcheck()
        for expected in (
            "01_first.cpp.md block 1 (md): ",
            "it does not compile",
            "prints 'something else', but run1 of the lesson prints 'ran 42'",
            "like=arrange1 names no trace, predict or run block of the lesson",
            "01_first.rust.md: needs a runnable program (```rust run)",
            "'::: quiz' does not belong in a companion file",
            "there is no lesson 07_missing.md",
            "requires 'copy1', which only learners who use C++ can see",
            "a program in another language belongs in the lesson's companion file",
        ):
            assert expected in out.stdout, f"selfcheck should report {expected!r}:\n{out.stdout[-6000:]}"
        assert out.returncode == 1
    finally:
        for rel in broken:
            (learn / rel).unlink()
        for rel, text in kept.items():
            (learn / rel).write_text(text)


# ----------------------------------------------------------------------------- the real course


def test_everything_on_algorithms_exists_in_every_language():
    exercises, _ = load_catalog()
    only = {m.id: m.lang for m in ls.load_course().modules if m.lang}
    missing = []
    for e in exercises:
        if e.track == "01_algorithms" or (e.is_lesson and "01" <= e.group[:2] <= "15"):
            missing += [f"{e.id} in {LANGS[k].name}" for k in langs.COMPILED if k not in e.languages()]
        elif e.group in only and only[e.group] not in e.languages():
            missing.append(f"{e.id} in {LANGS[only[e.group]].name}")
    assert not missing, f"{len(missing)} versions are missing: {', '.join(missing[:20])}"


def test_every_lesson_on_algorithms_has_its_companions():
    lessons = [x for m in ls.load_course().modules if "01" <= m.id[:2] <= "15" for x in m.lessons]
    missing = [f"{x.relpath} ({k})" for x in lessons for k in langs.COMPILED if k not in dict(x.companions)]
    assert not missing, f"{len(missing)} companions are missing: {', '.join(missing[:20])}"
