"""C++ and Rust answers (gymlib/langs.py, gymlib/bridge/): signatures, values, and the whole flow of an exercise.

The flow runs in a throwaway copy of the repo, like the tests of the GUI. A language whose compiler is not installed
is skipped.  Run:  .venv/bin/python -m pytest tooling_tests/test_languages.py -q
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from gymlib import langs
from gymlib.bridge import signatures as sig
from gymlib.bridge import wire
from gymlib.stubs import make_stub, split_solution
from tooling_tests.test_gui import REPO, TOKEN, call

ALG01 = "01_algorithms/01_arrays_hashing/alg01_two_sum"
ALG20 = "01_algorithms/04_stack/alg20_min_stack"
ALG31 = "01_algorithms/06_linked_lists/alg31_reverse_linked_list"


def _installed(lang: str) -> bool:
    try:
        langs.compiler(lang)
        return True
    except langs.ToolchainError:
        return False


COMPILED = [pytest.param(k, marks=pytest.mark.skipif(not _installed(k), reason=f"no compiler for {k}")) for k in langs.COMPILED]

# ----------------------------------------------------------------------------- signatures

INT, LONG, SIZE = wire.int_type(32, True), wire.int_type(64, True), wire.int_type(64, False)


@pytest.mark.parametrize(
    "text, want",
    [
        ("int", INT), ("const long long&", LONG), ("size_t", SIZE), ("std::uint32_t", wire.int_type(32, False)),
        ("const vector<int>&", ("seq", INT)), ("std::vector<std::vector<int> >&", ("seq", ("seq", INT))),
        ("vector<pair<string, long long>>", ("seq", ("tuple", ("str",), LONG))),
        ("optional<double>", ("opt", ("float",))), ("unordered_map<char, int>", ("map", ("char",), INT)),
        ("ListNode *", ("opt", ("node", "list"))), ("vector<TreeNode*>&", ("seq", ("opt", ("node", "tree")))),
        ("function<double()>", ("func", (), ("float",))), ("const function<bool(int, int)>&", ("func", (INT, INT), ("bool",))),
    ],
)
def test_cpp_types(text, want):
    assert sig.cpp_type(text) == want


@pytest.mark.parametrize(
    "text, want",
    [
        ("i32", INT), ("&[i64]", ("seq", LONG)), ("usize", SIZE), ("&str", ("str",)), ("char", ("uchar",)), ("&mut Vec<Vec<i32>>", ("seq", ("seq", INT))),
        ("Vec<(String, i64)>", ("seq", ("tuple", ("str",), LONG))), ("Option<f64>", ("opt", ("float",))), ("[i32; 2]", ("seq", INT)),
        ("Option<Box<ListNode>>", ("opt", ("node", "list"))), ("Option<Rc<RefCell<TreeNode>>>", ("opt", ("node", "tree"))),
        ("&HashMap<char, Vec<usize>>", ("map", ("uchar",), ("seq", SIZE))), ("impl Fn(i32) -> bool", ("func", (INT,), ("bool",))),
        ("Box<dyn FnMut() -> f64>", ("func", (), ("float",))),
    ],
)
def test_rust_types(text, want):
    assert sig.rust_type(text) == want


def _want(name, params, owner="", kind="function"):
    return sig.Wanted(name, params, {}, False, kind, owner)


def test_the_learners_own_names_for_types_are_understood():
    cpp = """
    using ll = long long;
    typedef vector<vector<ll>> Grid;
    template <class T> using Row = vector<T>;
    class Box { public: using Key = pair<ll, int>; void put(const Key& k, ll now); void put(const Key& k, ll now) {} };
    ll paths(Grid& grid, const vector<ll>& ll_costs) { return 0; }
    """
    paths, put = sig.find_cpp(cpp, [_want("paths", ["grid", "costs"]), _want("put", ["k", "now"], "Box", "method")])
    assert paths.returns == LONG and [p.type for p in paths.params] == [("seq", ("seq", LONG)), ("seq", LONG)]
    assert [p.type for p in put.params] == [("tuple", LONG, INT), LONG] and put.params[1].text == "long long"
    rust = """
    type Tree = Option<Rc<RefCell<TreeNode>>>;
    pub type Pairs = Vec<(i32, Num)>;
    type Num = i64;
    impl Iterator for Walk { type Item = i32; fn next(&mut self) -> Option<i32> { None } }
    pub fn largest(root: &Tree, item: Num) -> Pairs { vec![] }
    """
    (largest,) = sig.find_rust(rust, [_want("largest", ["root", "item"])])
    assert largest.returns == ("seq", ("tuple", INT, LONG)) and largest.params[1].type == LONG
    assert largest.params[0].type == ("opt", ("node", "tree")) and largest.params[0].text == "Option<Rc<RefCell<TreeNode>>>"


def test_a_method_whose_name_is_a_keyword_gets_another_one():
    source = "// gym: union is unite\nclass Sets { public: bool unite(int a, int b) { return a < b; } };"
    (unite,) = sig.find_cpp(source, [_want("union", ["a", "b"], "Sets", "method")])
    assert (unite.name, unite.wanted.name) == ("unite", "union")


def test_functions_are_found_in_cpp():
    source = """
    #include "gym.hpp"
    // int two_sum(string wrong) {
    template <class T> int helper(T x) { return two_sum(x, "int two_sum(char c) {"); }
    auto pick(const vector<int>& xs, int k = 3) -> optional<int> { return xs[k]; }
    class Box {
        int size() const { return 1; }
    public:
        explicit Box(int cap) : cap(cap) {}
        void put(vector<int>& xs) { put_all(xs); }
        void put_all(vector<int>& xs);
        int cap;
    };
    """
    found = sig.find_cpp(source, [_want("pick", ["xs", "k"]), _want("__init__", ["cap"], "Box", "init"), _want("put", ["xs"], "Box", "method"), _want("__len__", [], "Box", "method")])
    assert [n.name for n in found] == ["pick", "Box", "put", "size"]
    assert found[0].returns == ("opt", INT) and [p.back for p in found[0].params] == [False, False]
    assert found[2].params[0].back, "a void function hands its changed arguments back"
    with pytest.raises(sig.SignatureError, match="two_sum is missing"):
        sig.find_cpp(source, [_want("two_sum", ["a"])])
    with pytest.raises(sig.SignatureError, match="takes 2 argument"):
        sig.find_cpp(source, [_want("pick", ["xs"])])


def test_functions_are_found_in_rust():
    source = """
    use gym::*;
    // pub fn pick(wrong: u8) {}
    fn helper<'a>(x: &'a str) -> &'a str { "pub fn pick(x: char) {" }
    pub fn pick(mut xs: Vec<i32>, k: usize) -> Option<i32> { let c = '{'; None }
    pub struct Stack { items: Vec<i32> }
    impl Stack {
        pub fn new() -> Self { Stack { items: vec![] } }
        pub fn push_all(&mut self, xs: &[Vec<i32>], n: [i32; 2]) { }
        pub fn len(&self) -> usize { 0 }
    }
    fn hidden(x: i32) {}
    """
    found = sig.find_rust(source, [_want("pick", ["xs", "k"]), _want("__init__", [], "Stack", "init"), _want("push_all", ["xs", "n"], "Stack", "method"), _want("__len__", [], "Stack", "method")])
    assert [n.name for n in found] == ["pick", "new", "push_all", "len"]
    assert found[0].returns == ("opt", INT)
    assert [p.text for p in found[2].params] == ["Vec<Vec<i32>>", "[i32; 2]"] and found[2].params[0].ref == "&"
    with pytest.raises(sig.SignatureError, match="must be public"):
        sig.find_rust(source, [_want("hidden", ["x"])])


def test_values_that_do_not_fit_are_refused():
    def encode(t, v):
        out = []
        wire.encoder(t)(v, out, None)
        return b"".join(out)

    assert wire.decoder(("seq", INT))(encode(("seq", INT), [1, -2]), 0, None)[0] == [1, -2]
    for t, v in ((INT, 1 << 31), (SIZE, -1), (("seq", INT), [1, 1 << 40]), (("seq", wire.int_type(8, True)), [200]), (("char",), "é"), (("str",), 3)):
        with pytest.raises(wire.DoesNotFit, match="keep the types of the stub"):
            encode(t, v)


def test_stub_markers_of_other_languages():
    source = "// >>> HIDE\n// Notes\n// * one\n// <<< HIDE\nint f() {\n    // >>> SOLUTION\n    return 1;\n    // <<< SOLUTION\n}\nint g;  // <- x\n// >>> SOLUTION\nint h;\n// === STUB\n// int h;  // TODO\n// <<< SOLUTION\n"
    assert make_stub(source, lang="cpp") == "int f() {\n    // TODO: your code here\n    throw NotImplemented();\n}\nint g;  // <- x\nint h;  // TODO\n"
    code, notes = split_solution(source, "cpp")
    assert "return 1;" in code and ">>>" not in code and "TODO" not in code and notes == "Notes\n* one"


# ----------------------------------------------------------------------------- the flow of an exercise


@pytest.fixture(scope="module")
def gym(tmp_path_factory):
    root = tmp_path_factory.mktemp("gym-languages")
    for name in ("gym.py", "pyproject.toml"):
        shutil.copy2(REPO / name, root / name)
    shutil.copytree(REPO / "gymlib", root / "gymlib", ignore=shutil.ignore_patterns("__pycache__"))
    (root / "tests").mkdir()
    shutil.copy2(REPO / "tests" / "conftest.py", root / "tests" / "conftest.py")
    for rel in (ALG01, ALG20, ALG31):
        for ext in (".py", ".cpp", ".rs"):
            dst = (root / "solutions" / rel).with_suffix(ext)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2((REPO / "solutions" / rel).with_suffix(ext), dst)
        test = Path(rel).with_name(f"test_{Path(rel).name}.py")
        (root / "tests" / test).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / "tests" / test, root / "tests" / test)
    env = dict(os.environ, GYM_TEST_TIMEOUT="60", GYM_TRY_TIMEOUT="20", GYM_CALL_TIMEOUT="5", NO_COLOR="1")
    proc = subprocess.Popen(
        [sys.executable, "gym.py", "gui", "--no-browser", "--port", "0", "--token", TOKEN],
        cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    line = proc.stdout.readline()
    assert "running at http://127.0.0.1:" in line, line
    yield {"root": root, "port": int(line.split("127.0.0.1:")[1].split("/")[0]), "env": env}
    proc.terminate()
    proc.wait(timeout=10)


def cli(gym, *args, **env):
    return subprocess.run([sys.executable, "gym.py", *args], cwd=gym["root"], env=gym["env"] | env, capture_output=True, text=True, stdin=subprocess.DEVNULL)


def state(gym) -> dict:
    return json.loads((gym["root"] / ".gym" / "state.json").read_text())


def answer(gym, ex_id: str, code: str) -> dict:
    """Save an answer, run its tests, return the result."""
    status, detail = call(gym, "GET", f"/api/exercise/{ex_id}")
    assert status == 200, detail
    assert call(gym, "PUT", f"/api/exercise/{ex_id}/code", {"code": code})[0] == 200
    status, result = call(gym, "POST", f"/api/exercise/{ex_id}/test")
    assert status == 200, result
    return result


ANSWERS = {
    "cpp": {
        "right": ("alg01", 'vector<int> two_sum(const vector<long long>& a, long long t) { cout << "looking" << endl; unordered_map<long long, int> at; for (int j = 0; j < ssize(a); ++j) { if (at.contains(t - a[j])) return {at[t - a[j]], j}; at[a[j]] = j; } return {}; }'),
        "wrong": ("alg01", "vector<int> two_sum(const vector<long long>& a, long long t) { return {1, 0}; }"),
        "broken": ("alg01", "vector<int> two_sum(const vector<long long>& a, long long t) {\n    return undefined_name;\n}"),
        "renamed": ("alg01", "vector<int> twoSum(const vector<long long>& a, long long t) { return {}; }"),
        "narrow": ("alg01", "vector<int> two_sum(const vector<short>& a, long long t) { return {}; }"),
        "slow": ("alg01", "vector<int> two_sum(const vector<long long>& a, long long t) { for (int i = 0; i < ssize(a); ++i) for (int j = i + 1; j < ssize(a); ++j) if (a[i] + a[j] == t) return {i, j}; return {}; }"),
        "crash": ("alg31", "ListNode* reverse_list(ListNode* head) {\n    ListNode* prev = nullptr;\n    for (;;) {\n        ListNode* next = head->next;\n        head->next = prev;\n        prev = head;\n        head = next;\n    }\n}"),
        "range": ("alg01", "vector<int> two_sum(const vector<long long>& a, long long t) {\n    long long sum = 0;\n    for (int i = 0; i <= ssize(a); ++i) sum += a[i];\n    return {int(sum), 0};\n}"),
        "endless": ("alg01", "volatile unsigned ticks; vector<int> two_sum(const vector<long long>& a, long long t) { while (true) ++ticks; }"),
        "throws": ("alg01", 'vector<int> two_sum(const vector<long long>& a, long long t) { throw runtime_error("no idea"); }'),
    },
    "rust": {
        "right": ("alg01", 'pub fn two_sum(a: &[i64], t: i64) -> Vec<usize> { println!("looking"); let mut at = std::collections::HashMap::new(); for (j, x) in a.iter().enumerate() { if let Some(&i) = at.get(&(t - x)) { return vec![i, j]; } at.insert(*x, j); } vec![] }'),
        "wrong": ("alg01", "pub fn two_sum(a: &[i64], t: i64) -> Vec<usize> { vec![1, 0] }"),
        "broken": ("alg01", "pub fn two_sum(a: &[i64], t: i64) -> Vec<usize> {\n    undefined_name\n}"),
        "renamed": ("alg01", "fn two_sum(a: &[i64], t: i64) -> Vec<usize> { vec![] }"),
        "narrow": ("alg01", "pub fn two_sum(a: &[i16], t: i64) -> Vec<usize> { vec![] }"),
        "slow": ("alg01", "pub fn two_sum(a: &[i64], t: i64) -> Vec<usize> { for i in 0..a.len() { for j in i + 1..a.len() { if a[i] + a[j] == t { return vec![i, j]; } } } vec![] }"),
        "crash": ("alg31", "use gym::*;\npub fn reverse_list(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {\n    let mut n = head;\n    loop {\n        n = n.unwrap().next;\n    }\n}"),
        "range": ("alg01", "pub fn two_sum(a: &[i64], t: i64) -> Vec<usize> {\n    let mut sum = 0;\n    for i in 0..=a.len() { sum += a[i]; }\n    vec![sum as usize]\n}"),
        "endless": ("alg01", "pub fn two_sum(a: &[i64], t: i64) -> Vec<usize> { let mut n = 0u64; loop { n = std::hint::black_box(n.wrapping_add(1)); } }"),
        "throws": ("alg01", 'pub fn two_sum(a: &[i64], t: i64) -> Vec<usize> { panic!("no idea") }'),
    },
}


def run_answer(gym, lang: str, which: str) -> tuple[dict, str]:
    base, code = ANSWERS[lang][which]
    result = answer(gym, f"{base}@{lang}", ('#include "gym.hpp"\n' if lang == "cpp" else "") + code + "\n")
    return result, "\n".join(c["message"] + "\n" + c["details"] for c in result["cases"])


@pytest.mark.parametrize("lang", COMPILED)
def test_an_exercise_from_stub_to_pass(gym, lang):
    ex, ext = f"alg01@{lang}", langs.LANGS[lang].ext
    _, detail = call(gym, "GET", f"/api/exercise/{ex}")
    assert detail["lang"] == lang and detail["path"].endswith(ext) and detail["untouched"] and detail["status"] == "new"
    assert langs.LANGS[lang].unfinished in detail["code"] and "Exactly one valid pair" in detail["statement"]
    assert f"In {langs.LANGS[lang].name}" in detail["statement"] and "64 bits" in detail["statement"], "the note on the language"
    assert [v["key"] for v in detail["languages"]] == ["python", "cpp", "rust"]
    assert call(gym, "POST", f"/api/exercise/{ex}/test")[1] == {"untouched": True}
    assert call(gym, "POST", f"/api/exercise/{ex}/start")[1]["clock"] == "started"

    result, text = run_answer(gym, lang, "wrong")
    assert not result["ok"] and result["failed"] and not result["compile_error"] and "[1, 0] == [0, 1]" in text
    assert "gymlib/bridge" not in text, f"the learner sees the bridge's own code:\n{text}"
    made = next(c["call"] for c in result["cases"] if c["outcome"] == "fail")
    assert (made["code"], made["returned"], made["tryable"]) == ("two_sum([2, 7, 11, 15], 9)", "[1, 0]", True)

    result, _ = run_answer(gym, lang, "right")
    assert result["ok"] and result["record"]["seconds"] is not None, result
    exercises = state(gym)["exercises"]
    assert exercises[ex]["passes"] and not exercises.get("alg01", {}).get("passes"), "passes are kept per language"

    status, parts = call(gym, "POST", f"/api/exercise/{ex}/solution")
    assert status == 200 and "two_sum" in parts["reference"] and ">>>" not in parts["reference"] and "Complexity" in parts["notes"]
    _, reset = call(gym, "POST", f"/api/exercise/{ex}/reset")
    assert reset["backup"].endswith(ext) and (gym["root"] / reset["backup"]).exists()


def test_a_newer_time_on_the_header_does_not_break_the_build(gym):
    """A checkout can give files with the same contents a new time, and clang refuses a precompiled header after that."""
    header = gym["root"] / "gymlib" / "bridge" / "harness.hpp"
    for later in (0, 3600):
        os.utime(header, (time.time() + later, time.time() + later))
        code = ANSWERS["cpp"]["wrong"][1] + f"\n// {later}\n"  # another text, or the finished program is used again
        result = answer(gym, "alg01@cpp", '#include "gym.hpp"\n' + code)
        assert not result["compile_error"] and result["failed"], result["compile_error"]


@pytest.mark.skipif(not _installed("cpp"), reason="no compiler for cpp")
def test_a_copied_gym_builds_its_own_header(gym, tmp_path):
    """The precompiled header names the files that it was made from: a copy of the folder must not use the old one."""
    assert not run_answer(gym, "cpp", "wrong")[0]["compile_error"]
    copy = tmp_path / "copy"
    shutil.copytree(gym["root"], copy)
    source = copy / "exercises" / Path(ALG01).with_suffix(".cpp")
    source.write_text('#include "gym.hpp"\n' + ANSWERS["cpp"]["wrong"][1] + "\n// in another folder\n")
    out = subprocess.run([sys.executable, "gym.py", "test", "alg01", "--lang", "cpp"], cwd=copy, env=gym["env"], capture_output=True, text=True)
    assert "redefinition" not in out.stdout and "The call: two_sum([2, 7, 11, 15], 9)" in out.stdout, out.stdout[-3000:]


@pytest.mark.parametrize("lang", COMPILED)
def test_compiler_messages(gym, lang):
    for which, expected in (("broken", "undefined_name"), ("renamed", "missing" if lang == "cpp" else "must be public")):
        result, _ = run_answer(gym, lang, which)
        assert not result["ok"] and not result["cases"] and expected in result["compile_error"], result
        assert str(gym["root"]) not in result["compile_error"], "paths are shown relative to the gym"
    result, _ = run_answer(gym, lang, "broken")
    line = 3 if lang == "cpp" else 2
    assert f"alg01_two_sum{langs.LANGS[lang].ext}:{line}:" in result["compile_error"], result["compile_error"]
    _, tried = call(gym, "POST", f"/api/exercise/alg01@{lang}/try", {"source": "two_sum([1, 2], 3)"})
    assert not tried["ok"] and "undefined_name" in tried["compile_error"]


@pytest.mark.parametrize("lang", COMPILED)
@pytest.mark.parametrize(
    "which, expected",
    [
        ("narrow", {"cpp": "not a 16-bit integer", "rust": "not a 16-bit integer"}),
        ("slow", {"cpp": "too slow", "rust": "too slow"}),
        ("crash", {"cpp": "null pointer", "rust": "called `Option::unwrap()` on a `None` value (line 5 of"}),
        ("range", {"cpp": "out of bounds", "rust": "index out of bounds"}),
        ("endless", {"cpp": "endless loop", "rust": "endless loop"}),
        ("throws", {"cpp": "runtime_error: no idea", "rust": "no idea (line 1 of"}),
    ],
)
def test_what_went_wrong_is_explained(gym, lang, which, expected):
    result, text = run_answer(gym, lang, which)
    assert not result["ok"] and expected[lang] in text, text[:3000]
    if lang == "cpp" and which == "crash":
        assert "(line 5 of alg31_reverse_linked_list.cpp)" in text, text[:3000]
    if which in ("crash", "throws", "range"):
        made = next(c["call"] for c in result["cases"] if c["outcome"] == "fail")
        assert made["tryable"] and made["raised"] and expected[lang].split(" (")[0].split(": ")[-1] in made["raised"], made


@pytest.mark.skipif(not _installed("cpp"), reason="no compiler for cpp")
def test_a_slow_answer_does_not_slip_through_its_second_run(gym):
    """A slow answer is run a second time before it is refused. It may then fail the test's own time limit."""
    test = gym["root"] / "tests" / Path(ALG01).with_name("test_alg01_two_sum.py")
    kept = test.read_text()
    test.write_text(
        "from gymlib.loader import load_for\n\nm = load_for(__file__)\nruns = 0\n\n\n"
        "def test_large():\n    global runs\n    runs += 1  # 1: the answer, 2: the reference, 3: the answer again\n"
        "    assert m.two_sum([1] * 60_000 + [5, 6], 11) == [60_000, 60_001]\n    assert runs < 3, 'over its own limit'\n"
    )
    try:
        result, text = run_answer(gym, "cpp", "slow")
        assert not result["ok"] and "too slow" in text, text
    finally:
        test.write_text(kept)


@pytest.mark.parametrize("lang", COMPILED)
def test_a_given_function_calls_the_learners_answer(gym, lang, tmp_path):
    """A function without a SOLUTION block stays in Python. What it calls must be the answer, not the reference."""
    rel = Path("probe/xx01_twice.py")
    python = gym["root"] / "solutions" / rel
    python.parent.mkdir(exist_ok=True)
    python.write_text("def step(x: int) -> int:\n    # >>> SOLUTION\n    return x + 1\n    # <<< SOLUTION\n\n\ndef twice(x: int, k: int = 1) -> int:\n    return step(step(x)) * k\n")
    code = {"cpp": "int step(int x) { return x + 100; }\n", "rust": "pub fn step(x: i32) -> i32 { x + 100 }\n"}[lang]
    source = (tmp_path / rel).with_suffix(langs.LANGS[lang].ext)
    source.parent.mkdir()
    source.write_text(('#include "gym.hpp"\n' if lang == "cpp" else "") + code)
    program = (
        "from pathlib import Path\nfrom gymlib import bridge, loader\n"
        f"m = bridge.load({str(rel)!r}, {lang!r}, Path({str(tmp_path)!r}))\n"
        f"print(m.twice(1), m.twice(1, k=2), loader.load_file({str(python)!r}).twice(1))\n"
    )
    out = subprocess.run([sys.executable, "-c", program], cwd=gym["root"], env=gym["env"], capture_output=True, text=True)
    shutil.rmtree(python.parent)
    assert out.stdout.split() == ["201", "402", "3"], out.stdout + out.stderr


@pytest.mark.parametrize("lang", COMPILED)
def test_an_answer_with_its_own_names_for_types(gym, lang):
    base, code = ANSWERS[lang]["right"]
    if lang == "cpp":
        code = '#include "gym.hpp"\nusing ll = long long;\ntypedef vector<ll> Row;\n' + code.replace("const vector<long long>& a, long long t", "const Row& a, ll t")
    else:
        code = "type Num = i64;\npub type Pair = Vec<usize>;\n" + code.replace("a: &[i64], t: i64) -> Vec<usize>", "a: &[Num], t: Num) -> Pair")
    result = answer(gym, f"{base}@{lang}", code + "\n")
    assert result["ok"], result


@pytest.mark.parametrize("lang", COMPILED)
def test_try_it_in_another_language(gym, lang):
    base, code = ANSWERS[lang]["right"]
    call(gym, "GET", f"/api/exercise/{base}@{lang}")
    call(gym, "PUT", f"/api/exercise/{base}@{lang}/code", {"code": ('#include "gym.hpp"\n' if lang == "cpp" else "") + code})
    _, tried = call(gym, "POST", f"/api/exercise/{base}@{lang}/try", {"source": "two_sum([2, 7, 11, 15], 9)"})
    assert tried["ok"] and tried["value"] == "[0, 1]" and "looking" in tried["stdout"], tried
    typed = {"cpp": "vector<long long> v{2, 7, 11, 15};\ntwo_sum(v, 9)", "rust": "let v = vec![2, 7, 11, 15];\ntwo_sum(&v, 9)"}[lang]
    _, tried = call(gym, "POST", f"/api/exercise/{base}@{lang}/try", {"source": typed})
    assert tried["ok"] and tried["value"] == "[0, 1]", tried
    _, tried = call(gym, "POST", f"/api/exercise/{base}@{lang}/try", {"source": "while (true) {}" if lang == "cpp" else "loop {}"})
    assert tried["ok"] is False and tried["error"].startswith("This box reads calls"), tried


@pytest.mark.parametrize("lang", COMPILED)
def test_command_line(gym, lang):
    name = langs.LANGS[lang].name
    out = cli(gym, "start", "alg20", "--lang", lang)
    assert out.returncode == 0 and f"alg20@{lang}" in out.stdout and langs.LANGS[lang].ext in out.stdout, out.stdout + out.stderr
    assert cli(gym, "test", "alg20", "--lang", lang, "--solution").returncode == 0
    try:
        out = cli(gym, "lang", name)
        assert out.returncode == 0 and name in out.stdout and state(gym)["lang"] == lang
        assert f"alg20@{lang}" in cli(gym, "list", "alg").stdout
        out = cli(gym, "test", "alg20")
        assert out.returncode == 1 and "untouched stub" in out.stdout and langs.LANGS[lang].ext in out.stdout
        out = cli(gym, "test", "alg20", "--lang", "python")
        assert "alg20 is still the untouched stub" in out.stdout
        _, listing = call(gym, "GET", "/api/exercises")
        assert listing["language"]["active"] == lang and all(e["lang"] == lang for e in listing["exercises"])
    finally:
        assert cli(gym, "lang", "python").returncode == 0
    assert "lang" not in state(gym)


@pytest.mark.parametrize("lang", COMPILED)
def test_running_the_reference_writes_nothing(gym, lang):
    stub = (gym["root"] / "exercises" / ALG31).with_suffix(langs.LANGS[lang].ext)
    stub.unlink(missing_ok=True)
    file = gym["root"] / ".gym" / "state.json"
    before = file.read_bytes() if file.exists() else None
    assert cli(gym, "test", "alg31", "--lang", lang, "--solution").returncode == 0
    assert not stub.exists() and (file.read_bytes() if file.exists() else None) == before


@pytest.mark.parametrize("lang", COMPILED)
def test_selfcheck_finds_a_slow_answer_that_passes_and_leaves_no_programs(gym, lang):
    """The programs of its temporary stubs are of no use to anybody afterwards."""
    slow = (gym["root"] / "tests" / "slow" / ALG01).with_suffix(langs.LANGS[lang].ext)
    slow.parent.mkdir(parents=True, exist_ok=True)
    solution = (gym["root"] / "solutions" / ALG01).with_suffix(slow.suffix)
    base, code = ANSWERS[lang]["slow"]
    slow.write_text(('#include "gym.hpp"\n' if lang == "cpp" else "") + code + "\n")
    out = cli(gym, "selfcheck", "--lang", lang, "alg01")
    assert out.returncode == 0 and "1 exercises" in out.stdout and "0 problem(s)" in out.stdout, out.stdout + out.stderr
    mains = [p.read_text() for p in (gym["root"] / ".gym" / "build" / "programs").glob(f"*{slow.suffix}")]
    assert any(str(solution) in text for text in mains) and not any("gym-selfcheck-" in text for text in mains)
    slow.write_text(solution.read_text())
    out = cli(gym, "selfcheck", "--lang", lang, "alg01")
    shutil.rmtree(gym["root"] / "tests" / "slow")
    assert out.returncode == 1 and "passes every test" in out.stdout, out.stdout + out.stderr


def test_a_missing_compiler_is_explained(gym):
    nowhere = {"PATH": "/nonexistent", "HOME": "/nonexistent", "GYM_CXX": "", "GYM_RUSTC": ""}
    for lang, advice in (("cpp", "xcode-select --install"), ("rust", "https://rustup.rs")):
        out = cli(gym, "test", "alg01", "--lang", lang, "--solution", **nowhere)
        assert out.returncode == 1 and advice in out.stderr and "Traceback" not in out.stderr, out.stderr
        out = cli(gym, "lang", lang, **nowhere)
        assert out.returncode == 1 and advice in out.stderr
    out = cli(gym, "lang", "cobol")
    assert out.returncode == 1 and "Unknown language" in out.stderr


# ----------------------------------------------------------------------------- Try it, in the words of the language

CALLS = [  # (language, what is typed, what the function f receives)
    ("cpp", "f({2, 7, 11}, 9)", ([2, 7, 11], 9)),
    ("cpp", "f({{1, 2}, {3}}, true, nullptr);", ([[1, 2], [3]], True, None)),
    ("cpp", 'f({"eat", "tea"}, \'c\') // what comes back', (["eat", "tea"], "c")),
    ("cpp", "vector<int> v{1, 2};\nf(v, INT_MIN, -1LL, 1'000)", ([1, 2], -(2**31), -1, 1000)),
    ("cpp", "std::vector<std::vector<int>> g = {{1}, {2}}; f(g)", ([[1], [2]],)),
    ("cpp", "vector<vector<int>> g(2, vector<int>(3, 7)); f(g)", ([[7, 7, 7], [7, 7, 7]],)),
    ("cpp", 'const string s = "a{b}"; auto k = 7 / 2 > 3 && !false; f(s, k)', ("a{b}", True)),
    ("cpp", 'f(string("ab"), vector<int>{}, {})', ("ab", [], [])),
    ("cpp", """string s("abc"); string t(3, 'a'); string u{"b"}; f(s, t, u)""", ("abc", "aaa", "b")),
    ("cpp", "int k(3); long long n{4}; double x{}; bool b(true); f(k, n, x, b)", (3, 4, 0, True)),
    ("cpp", "vector<vector<vector<int>>> v(2, vector<vector<int>>(1, vector<int>(2, 0))); v[0][0][1] = 5; f(v)", ([[[0, 5]], [[0, 0]]],)),
    ("rust", "let mut m = vec![vec![1; 2]; 3]; m[1][0] = 0; f(&m)", ([[1, 1], [0, 1], [1, 1]],)),
    ("rust", "f(&[2, 7, 11], 9)", ([2, 7, 11], 9)),
    ("rust", "let mut v = vec![vec![1, 2], vec![]];\nf(&mut v, 3usize, true)", ([[1, 2], []], 3, True)),
    ("rust", 'let s: Vec<i32> = vec![0; 3]; f(&s, "ab".to_string(), String::from("x"))', ([0, 0, 0], "ab", "x")),
    ("rust", "f(Some(3), None, i32::MIN, i64::MAX, 1_000i64)", (3, None, -(2**31), 2**63 - 1, 1000)),
    ("rust", "f(HashMap::from([(1, vec![2, 3])]), HashSet::from([1, 2]))", ({1: [2, 3]}, {1, 2})),
    ("rust", '&["a", "b"].map(String::from); f(vec!["a", "b"].iter().map(|s| s.to_string()))', None),
]


@pytest.mark.parametrize(("lang", "typed", "received"), CALLS, ids=lambda x: x if isinstance(x, str) else "")
def test_a_call_can_be_written_as_in_the_language(lang, typed, received):
    from gymlib.bridge import calls

    names = dict(calls.HELPERS)
    names["f"] = lambda *args: args
    if received is None:
        received = (["a", "b"],)
    *before, last = calls.to_python(typed, lang).split("\n")
    exec("\n".join(before), names)
    assert eval(last, names) == received


@pytest.mark.parametrize("lang", langs.COMPILED)
def test_a_call_in_python_stays_as_it_is(lang):
    from gymlib.bridge import calls

    for typed in (
        "f([2, 7], len(x) // 2)",
        "to_list(reverse_list(from_list([1, 2, 3])))",
        "for x in range(3):\n    print(f(x) // 2)",
        "def g(x) -> int:\n    return x + 1\nf(g(1), {1: 2})",
        "x = 1  # it's one\nf(x, 'a', None, True)",
    ):
        assert calls.to_python(typed, lang) == typed
    with pytest.raises(calls.CannotRead, match="Write a call such as two_sum"):
        calls.to_python("for (int i = 0; i < 3; i++) f(i);" if lang == "cpp" else 'println!("{:?}", f(1));', lang)
