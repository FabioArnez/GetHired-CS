"""The flashcards on C++ and Rust: what each answer says is what the compiler and the program do."""

import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gymlib import langs  # noqa: E402
from gymlib.bridge import build, program  # noqa: E402
from gymlib.quiz import THEORY, bank_lang, load_cards, parse_file  # noqa: E402

BANKS = {bank_lang(p.stem): p for p in sorted(THEORY.glob("[0-9]*.md")) if bank_lang(p.stem)}
CARDS = [(lang, c) for lang, path in BANKS.items() for c in parse_file(path)]
FENCE = re.compile(r"```(\w+)\n(.*?)```", re.S)
CLAIM = re.compile(r"\*\*It (prints|does not compile|panics|is undefined)\.?\*\*(?: `([^`]+)`| \((E\d{4})\)\.?)?")


def test_the_banks_are_there():
    assert set(BANKS) == {"cpp", "rust"}
    for path in BANKS.values():
        cards = parse_file(path)
        assert len(cards) >= 20 and [c.n for c in cards] == list(range(1, len(cards) + 1)), path.name
        assert len({c.text for c in cards}) == len(cards), f"{path.name}: two questions with the same words"
        kinds = [CLAIM.match(c.answer)[1] for c in cards]
        assert max(kinds.count(k) for k in set(kinds)) <= 0.7 * len(kinds), f"{path.name}: too easy to guess"


@pytest.mark.parametrize("lang, card", CARDS, ids=[c.key for _, c in CARDS])
def test_a_card_says_what_happens(lang, card):
    try:
        langs.compiler(lang)
    except langs.ToolchainError as exc:
        pytest.skip(str(exc))
    blocks = FENCE.findall(card.body)
    assert len(blocks) == 1 and blocks[0][0] == lang, "one program between the question and the answer"
    claim = CLAIM.match(card.answer)
    assert claim, f"the answer starts with **It prints** `...`, **It does not compile**, **It panics** or **It is undefined**: {card.answer[:60]!r}"
    kind, printed, number = claim.groups()
    code = blocks[0][1]
    if kind == "does not compile":
        assert (number is not None) == (lang == "rust"), "Rust's errors have a number: name it"
        error = build.check(program._source(code, lang), lang)
        assert error is not None, "it compiles"
        assert not number or f"[{number}]" in error, f"another error than {number}: {error[:300]}"
        return
    ran = program.run(code, lang, 20)
    if kind == "prints":
        assert ran["ok"] and ran["stdout"].strip() == printed, ran
    elif kind == "panics":
        assert lang == "rust" and not ran["ok"] and "panicked" in ran["error"], ran
    else:
        assert lang == "cpp" and _undefined(code), "the sanitizers find nothing wrong"


def _undefined(code: str) -> bool:
    import os

    exe = build.program(program._source(code, "cpp"), "cpp", checked=True)
    env = dict(os.environ, ASAN_OPTIONS="handle_abort=1:detect_leaks=0:color=never")
    status, _, err, _ = program._capped([str(exe)], 20, env)
    return status != 0 and ("Sanitizer" in err or "runtime error" in err)


def test_a_bank_is_for_those_who_use_its_language():
    def files(**kw):
        return {c.file for c in load_cards(**kw)}

    assert {"11_cpp", "12_rust"} <= files()
    assert not {"11_cpp", "12_rust"} & files(langs=["python"])
    assert "12_rust" in files(langs=["python", "rust"]) and "11_cpp" not in files(langs=["python", "rust"])
    assert files(topic="cpp", langs=["python"]) == {"11_cpp"}, "asked for by name"


# What the answers recommend instead, by card: (card, what to write in main, what it prints, what stands before main)
ADVICE = [
    ("11_cpp#Q6", "auto a = make_unique<int>(7); auto b = move(a); cout << *b << (a == nullptr);", "71", ""),
    ("11_cpp#Q8", "vector<int> xs{4, 5}; int best = -1; cout << (best < (int)xs.size()) << (best < ssize(xs));", "11", ""),
    ("11_cpp#Q10", "int n = 100'000; cout << 1LL * n * n;", "10000000000", ""),
    ("11_cpp#Q13", "vector<double> xs{0.5, 0.5, 0.5}; cout << accumulate(xs.begin(), xs.end(), 0.0);", "1.5", ""),
    ("11_cpp#Q17", "map<Point, int> m; m[{1, 2}] = 3; cout << m.size();", "1", "struct Point { int x, y; auto operator<=>(const Point&) const = default; };"),
    ("11_cpp#Q19", "priority_queue<int, vector<int>, greater<int>> h; h.push(3); h.push(1); cout << h.top();", "1", ""),
    ("11_cpp#Q20", "set<int> s{1, 2, 3, 4}; erase_if(s, [](int x) { return x % 2 == 0; }); cout << s.size();", "2", ""),
    ("11_cpp#Q21", "try { vector<int> xs{1}; xs.at(1); } catch (const out_of_range&) { cout << 1; }", "1", ""),
    ("11_cpp#Q22", "vector<int> xs{1, 2, 3, 2}, ys = xs; xs.erase(remove(xs.begin(), xs.end(), 2), xs.end()); erase(ys, 2); cout << xs.size() << ys.size();", "22", ""),
    ("11_cpp#Q24", 'cout << string("abc") + "def" << "abc"s + "def";', "abcdefabcdef", ""),
    ("11_cpp#Q25", "vector<bool> seen(3); for (auto&& x : seen) x = true; cout << seen[0];", "1", ""),
    ("11_cpp#Q26", "int n = 0; auto c = [&n]() { n += 1; }; c(); auto d = [n]() mutable { n += 1; }; d(); cout << n;", "1", ""),
    ("11_cpp#Q27", "function<int(int)> f = [&](int n) { return n < 2 ? 1 : n * f(n - 1); }; auto g = [](auto&& self, int n) -> int { return n < 2 ? 1 : n * self(self, n - 1); }; cout << f(5) << g(g, 5);", "120120", ""),
    ("12_rust#Q4", 'let mut w = vec![String::from("tea"), String::from("milk")]; let t = std::mem::take(&mut w[0]); let f = w.swap_remove(0); println!("{t} {f:?} {w:?}");', 'tea "" ["milk"]', ""),
    ("12_rust#Q9", 'let mut xs = vec![1, 2]; xs.swap(0, 1); let (a, b) = xs.split_at_mut(1); std::mem::swap(&mut a[0], &mut b[0]); println!("{xs:?}");', "[1, 2]", ""),
    ("12_rust#Q11", 'println!("{}", longer("tea", "milk"));', "milk", "fn longer<'a>(a: &'a str, b: &'a str) -> &'a str { if a.len() >= b.len() { a } else { b } }"),
    ("12_rust#Q15", 'let n: i32 = 100_000; println!("{}", n as i64 * n as i64);', "10000000000", ""),
    ("12_rust#Q17", 'let mut xs: Vec<f64> = vec![2.5, 1.5]; xs.sort_by(|a, b| a.total_cmp(b)); println!("{xs:?}");', "[1.5, 2.5]", ""),
    ("12_rust#Q18", 'let p = HashMap::from([("tea", 3)]); println!("{}", p.get("milk").copied().unwrap_or(0));', "0", ""),
    ("12_rust#Q20", 'use std::cmp::Reverse; let mut h = BinaryHeap::from(vec![Reverse((2, 1)), Reverse((1, 5))]); println!("{:?}", h.pop());', "Some(Reverse((1, 5)))", ""),
    ("12_rust#Q21", 'let s = String::from("tea"); println!("{} {:?}", s.as_bytes()[0], s.chars().next());', "116 Some('t')", ""),
    ("12_rust#Q25", 'println!("{}", std::mem::size_of::<Option<Box<Node>>>() == std::mem::size_of::<usize>());', "true", "struct Node { next: Option<Box<Node>> }"),
]


@pytest.mark.parametrize("key, body, printed, before", ADVICE, ids=[a[0] for a in ADVICE])
def test_what_an_answer_recommends_works(key, body, printed, before):
    lang = bank_lang(key.partition("#")[0])
    try:
        langs.compiler(lang)
    except langs.ToolchainError as exc:
        pytest.skip(str(exc))
    main = f"int main() {{ {body} }}" if lang == "cpp" else f"#[allow(unused)]\nuse std::collections::*;\nfn main() {{ {body} }}"
    ran = program.run(f"{before}\n{main}\n", lang, 20)
    assert ran["ok"] and ran["stdout"].strip() == printed, ran
