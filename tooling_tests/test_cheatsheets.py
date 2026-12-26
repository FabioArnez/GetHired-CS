"""The cheat sheets in cheatsheets/ must stay correct: every snippet compiles, every `# -> value` line and every
Code/Result table row of the Python sheet evaluates to what it shows, the algorithm templates agree with brute force,
the NumPy and PyTorch formulas agree with library references (the Tensor Puzzles also follow their rules), and
every exercise id they mention exists.

Run:  .venv/bin/python -m pytest tooling_tests/test_cheatsheets.py -q
"""

from __future__ import annotations

import __future__
import ast
import itertools
import math
import random
import re
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
import torch
import torch.nn.functional as F

from gymlib import cheatsheets as cs
from gymlib import langs
from gymlib import lessons as ls
from gymlib.bridge import program
from gymlib.catalog import load_catalog
from gymlib.runner import run_snippet

SHEETS = Path(__file__).resolve().parent.parent / "cheatsheets"
DEBUG_ONLY = ("assert_allclose(mine", "assert_close(mine")  # helper snippets that use placeholder names


def fences(name: str) -> list[str]:
    return re.findall(r"```python\n(.*?)```", (SHEETS / f"{name}.md").read_text(), re.S)


def run_sheet(name: str) -> dict:
    ns: dict = {}
    for i, code in enumerate(fences(name)):
        compiled = compile(code, f"{name}.md block {i}", "exec", flags=__future__.annotations.compiler_flag)
        if not any(marker in code for marker in DEBUG_ONLY):
            exec(compiled, ns)
    return ns


@pytest.mark.parametrize("name", cs.ORDER)
def test_sheet_parses_and_mentions_real_exercises(name):
    text = (SHEETS / f"{name}.md").read_text()
    assert text.startswith(f"# {cs.load_sheets()[cs.ORDER.index(name)].title} cheat sheet")
    for i, code in enumerate(fences(name)):
        compile(code, f"{name}.md block {i}", "exec", flags=__future__.annotations.compiler_flag)
    ids = {e.id for e in load_catalog()[0]}
    mentioned = set(re.findall(r"\b((?:py|alg|np|pt|ar|wm|un|rl|db|ds|pe)\d{2})\b", text))
    assert mentioned <= ids, f"{name}.md mentions unknown exercises: {sorted(mentioned - ids)}"


# ----------------------------------------------------------------------------- C++ and Rust

SHOWS = re.compile(r"^(?P<code>\S.*?);\s+// -> (?P<want>.+?)(?:\s{2,}.*)?$")  # value ends at two spaces
COMPILED = {
    "cpp": (
        """static int wrong = 0;
template <class T> void shows(const T& got, const char* want, const char* code) {
    if (show(got) != want) { wrong = 1; cout << code << " gives " << show(got) << ", the sheet shows " << want << "\\n"; }
}
int main() {
%s
    return wrong;
}""",
        '    shows((%s), R"gym(%s)gym", R"gym(%s)gym");',
    ),
    "rust": (
        """fn shows(got: String, want: &str, code: &str) {
    if got != want { println!("{code} gives {got}, the sheet shows {want}"); std::process::exit(1); }
}
fn main() {
%s
}""",
        '    shows(format!("{:?}", %s), r#"%s"#, r#"%s"#);',
    ),
}
TEMPLATE_CHECKS = {
    "cpp": """
int main() {
    auto check = [](bool ok, const char* what) { if (!ok) { cout << what << "\\n"; exit(1); } };
    mt19937 gen(1);
    auto pick = [&](int lo, int hi) { return uniform_int_distribution<int>(lo, hi)(gen); };
    for (int t = 0; t <= 20; ++t) check(first_true(0, 20, [&](long long x) { return x >= t; }) == t, "first_true");
    for (int round = 0; round < 300; ++round) {
        int n = pick(1, 7);
        vector<int> nums(n), later(n, -1);
        for (int& x : nums) x = pick(0, 5);
        for (int i = 0; i < n; ++i)
            for (int j = n - 1; j > i; --j) if (nums[j] > nums[i]) later[i] = nums[j];
        check(next_greater(nums) == later, "next_greater");

        ListNode* head = nullptr;
        for (int i = n - 1; i >= 0; --i) head = new ListNode(nums[i], head);
        vector<int> back(nums.rbegin(), nums.rend()), seen;
        for (ListNode* p = head = reversed(head); p; p = p->next) seen.push_back(p->val);
        check(seen == back, "reversed");
        seen.clear();
        for (ListNode* p = without(head, 3); p; p = p->next) seen.push_back(p->val);
        erase(back, 3);
        check(seen == back, "without");

        // cheapest: against repeated relaxation; union-find: against reachability
        vector<vector<pair<int, int>>> graph(n);
        vector<vector<int>> linked(n, vector<int>(n));
        UnionFind sets(n);
        for (int i = 0; i < n; ++i) linked[i][i] = 1;
        for (int e = pick(0, 10); e > 0; --e) {
            int a = pick(0, n - 1), b = pick(0, n - 1);
            graph[a].push_back({b, pick(0, 9)});
            linked[a][b] = linked[b][a] = 1;
            sets.join(a, b);
        }
        vector<long long> dist(n, LLONG_MAX);
        dist[0] = 0;
        for (int k = 0; k < n; ++k) for (int u = 0; u < n; ++u) for (auto [v, c] : graph[u])
            if (dist[u] != LLONG_MAX) dist[v] = min(dist[v], dist[u] + c);
        check(cheapest(graph, 0) == dist, "cheapest");
        for (int k = 0; k < n; ++k) for (int i = 0; i < n; ++i) for (int j = 0; j < n; ++j) linked[i][j] |= linked[i][k] & linked[k][j];
        for (int i = 0; i < n; ++i) for (int j = 0; j < n; ++j) check((sets.find(i) == sets.find(j)) == linked[i][j], "UnionFind");
    }
    check(distances({"..#", "#..", "..."}, 0, 0) == vector<vector<int>>{{0, 1, -1}, {-1, 2, 3}, {4, 3, 4}}, "distances");
    check(height(new TreeNode(1, new TreeNode(2, new TreeNode(3)), nullptr)) == 3 && height(nullptr) == 0, "height");
}""",
    "rust": """
fn list(nums: &[i32]) -> Option<Box<ListNode>> {
    let mut head = None;
    for &val in nums.iter().rev() { head = Some(Box::new(ListNode { val, next: head })); }
    head
}
fn values(head: &Option<Box<ListNode>>) -> Vec<i32> {
    let (mut out, mut cur) = (vec![], head);
    while let Some(node) = cur { out.push(node.val); cur = &node.next; }
    out
}
fn main() {
    let mut seed = 1u64;
    let mut pick = |lo: i32, hi: i32| {
        seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17;
        lo + (seed % (hi - lo + 1) as u64) as i32
    };
    for t in 0..=20 { assert_eq!(first_true(0, 20, |x| x >= t), t); }
    for _ in 0..300 {
        let n = pick(1, 7) as usize;
        let nums: Vec<i32> = (0..n).map(|_| pick(0, 5)).collect();
        let later: Vec<i32> = (0..n).map(|i| nums[i..].iter().copied().find(|&x| x > nums[i]).unwrap_or(-1)).collect();
        assert_eq!(next_greater(&nums), later);
        assert_eq!(total(&list(&nums)), nums.iter().sum::<i32>());
        assert_eq!(values(&reversed(list(&nums))), nums.iter().rev().copied().collect::<Vec<_>>());
        assert_eq!(values(&without(list(&nums), 3)), nums.iter().copied().filter(|&x| x != 3).collect::<Vec<_>>());

        // cheapest: against repeated relaxation; union-find: against reachability
        let mut graph = vec![vec![]; n];
        let mut linked = vec![vec![false; n]; n];
        let mut sets = UnionFind::new(n);
        for i in 0..n { linked[i][i] = true; }
        for _ in 0..pick(0, 10) {
            let (a, b) = (pick(0, n as i32 - 1) as usize, pick(0, n as i32 - 1) as usize);
            graph[a].push((b, pick(0, 9) as i64));
            linked[a][b] = true;
            linked[b][a] = true;
            sets.join(a, b);
        }
        let mut dist = vec![None; n];
        dist[0] = Some(0i64);
        for _ in 0..n { for u in 0..n { for &(v, c) in &graph[u] {
            if let Some(d) = dist[u] { if dist[v].is_none_or(|old| d + c < old) { dist[v] = Some(d + c); } }
        } } }
        assert_eq!(cheapest(&graph, 0), dist);
        for k in 0..n { for i in 0..n { for j in 0..n { if linked[i][k] && linked[k][j] { linked[i][j] = true; } } } }
        for i in 0..n { for j in 0..n { assert_eq!(sets.find(i) == sets.find(j), linked[i][j]); } }
    }
    let grid: Vec<Vec<char>> = ["..#", "#..", "..."].iter().map(|r| r.chars().collect()).collect();
    assert_eq!(distances(&grid, 0, 0), [[0, 1, -1], [-1, 2, 3], [4, 3, 4]]);
    let node = |left| Some(Rc::new(RefCell::new(TreeNode { val: 1, left, right: None })));
    assert_eq!((height(&node(node(None))), height(&None)), (2, 0));
}""",
}


@pytest.mark.parametrize("lang", COMPILED)
def test_every_snippet_in_a_compiled_language(lang):
    """Every block compiles, and every `// -> value` line gives what it shows."""
    try:
        langs.compiler(lang)
    except langs.ToolchainError as exc:
        pytest.skip(str(exc))
    main, line_check = COMPILED[lang]

    def problem(block) -> str | None:
        info, code = block
        if "// -> " not in code:
            return program.fence_problem(code, lang, info[1:])
        lines = [line_check % (m["code"], m["want"], m["code"]) if (m := SHOWS.match(line)) else "    " + line for line in code.splitlines()]
        assert sum("shows(" in x for x in lines) == code.count("// -> "), f"a line with '// ->' is not checked in:\n{code}"
        ran = run_snippet(main % "\n".join(lines), 20, lang=lang)
        return None if ran["ok"] else ran["stdout"] + ran["error"]

    blocks = [(info, code) for info, code in ls.fences((SHEETS / f"{lang}.md").read_text()) if info and info[0] == lang]
    assert len(blocks) > 15
    with ThreadPoolExecutor(6) as pool:
        wrong = [f"{code}\n=> {found}" for (_, code), found in zip(blocks, pool.map(problem, blocks)) if found]
    assert not wrong, "\n\n".join(wrong)


@pytest.mark.parametrize("lang", COMPILED)
def test_templates_in_a_compiled_language_match_brute_force(lang):
    try:
        langs.compiler(lang)
    except langs.ToolchainError as exc:
        pytest.skip(str(exc))
    uses, parts = set(), []
    for info, code in ls.fences((SHEETS / f"{lang}.md").read_text()):
        top = re.search(r"^(?:pub )?(?:fn|struct|template|impl|\w[\w<>:, ]*\*? ?\w+\(.*\) \{(?: +//.*)?$)", code, re.M)
        if info and info[0] == lang and "part" not in info and "// -> " not in code and top:
            uses |= {line for line in code.splitlines() if line.startswith("use ")}
            parts.append("\n".join(line for line in code.splitlines() if not line.startswith("use ")))
    ran = run_snippet("\n".join([*sorted(uses), *parts, TEMPLATE_CHECKS[lang]]), 20, lang=lang)
    assert ran["ok"], ran["stdout"] + ran["error"]


ARROW = re.compile(r"^(?P<code>\S.*?)\s+# -> (?P<want>.+?)(?:\s{2,}.*)?$")  # value ends at two spaces
CODE_CELL = re.compile(r"^`([^`]+)`$")
FLAGS = __future__.annotations.compiler_flag


def _expression_tail(code: str) -> tuple[str, str]:
    """Split `stmt; stmt; expr` into ('stmt; stmt; ', 'expr'); a plain expression gives ('', code)."""
    for head, tail in [("", code), *([code.rsplit(";", 1)] if ";" in code else [])]:
        try:
            compile(tail.strip(), "<arrow>", "eval")
        except SyntaxError:
            continue
        return (f"{head}; " if head else ""), tail.strip()
    raise AssertionError(f"no expression before '# ->' in: {code}")


def _assert_shows(ns: dict, code: str, want: str, where: str) -> None:
    got = eval(code, ns)
    try:
        expected = eval(want, ns)
    except Exception:  # not a Python literal: compare with the printed form
        assert repr(got) == want, f"{where}: `{code}` gives {got!r}, the sheet shows {want}"
        return
    assert got == expected, f"{where}: `{code}` gives {got!r}, the sheet shows {want}"


def _cells(row: str) -> list[str]:
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row.strip().strip("|"))]


def test_python_sheet_examples_evaluate_as_shown():
    ns: dict = {}
    lines = (SHEETS / "python.md").read_text().splitlines()
    checked, i = 0, 0
    while i < len(lines):
        if lines[i].startswith("```python"):
            start, body = i + 1, []
            i += 1
            while not lines[i].startswith("```"):
                m = ARROW.match(lines[i])
                if m:
                    head, expr = _expression_tail(m["code"])
                    body.append(f"{head}__shows__({expr!r}, {m['want']!r}, {i + 1})")
                    checked += 1
                else:
                    body.append(lines[i])
                i += 1
            ns["__shows__"] = lambda code, want, n: _assert_shows(ns, code, want, f"python.md:{n}")
            exec(compile("\n".join(body), f"python.md:{start}", "exec", flags=FLAGS), ns)
        elif lines[i].startswith("|") and i + 1 < len(lines) and lines[i + 1].startswith("|---"):
            header = _cells(lines[i])
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                if "Code" in header and "Result" in header:
                    cells = _cells(lines[i])
                    code, want = (CODE_CELL.match(cells[header.index(k)]) for k in ("Code", "Result"))
                    assert code and want, f"python.md:{i + 1}: Code and Result must each be one code span"
                    _assert_shows(ns, code[1], want[1], f"python.md:{i + 1}")
                    checked += 1
                i += 1
            continue
        i += 1
    assert checked > 150, checked  # the sheet shows its results almost everywhere


def test_algorithm_templates_match_brute_force():
    g = run_sheet("algorithms")
    rng = random.Random(0)
    for _ in range(60):
        n = rng.randint(0, 8)
        a = [rng.randint(-5, 5) for _ in range(n)]
        t = rng.randint(-6, 6)
        pairs = any(a[i] + a[j] == t for i in range(n) for j in range(i + 1, n))
        assert (g["two_sum"](a, t) != []) == pairs, (a, t)
        brute = sum(sum(a[i:j]) == t for i in range(n) for j in range(i + 1, n + 1))
        assert g["count_subarrays_with_sum"](a, t) == brute, (a, t)
        s = "".join(rng.choice("abc") for _ in range(n))
        longest = max((j - i for i in range(n + 1) for j in range(i, n + 1) if len(set(s[i:j])) == j - i), default=0)
        assert g["longest_without_repeats"](s) == longest, s
        if n:
            k = rng.randint(1, n)
            assert g["window_maxima"](a, k) == [max(a[i:i + k]) for i in range(n - k + 1)], (a, k)
            assert g["k_largest"](a, k) == sorted(a, reverse=True)[:k], (a, k)
            assert g["max_subarray"](a) == max(sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1)), a
        incr = [c for r in range(n + 1) for c in itertools.combinations(a, r) if all(x < y for x, y in zip(c, c[1:]))]
        assert g["lis_length"](a) == max(map(len, incr)), a
        x = rng.randint(-6, 6)
        assert g["lower_bound"](sorted(a), x) == sum(v < x for v in a), (a, x)
        s1, s2 = ("".join(rng.choice("ab") for _ in range(rng.randint(0, 5))) for _ in range(2))

        @lru_cache(None)
        def edit(i: int, j: int) -> int:
            if i == len(s1) or j == len(s2):
                return len(s1) - i + len(s2) - j
            if s1[i] == s2[j]:
                return edit(i + 1, j + 1)
            return 1 + min(edit(i + 1, j), edit(i, j + 1), edit(i + 1, j + 1))

        assert g["edit_distance"](s1, s2) == edit(0, 0), (s1, s2)
        coins, amount = sorted({rng.randint(1, 6) for _ in range(3)}), rng.randint(0, 15)
        ways = sum(1 for counts in itertools.product(*(range(amount // c + 1) for c in coins))
                   if sum(c * k for c, k in zip(coins, counts)) == amount)
        assert g["count_coin_combinations"](coins, amount) == ways, (coins, amount)
        pal = sum(s[i:j] == s[i:j][::-1] for i in range(n) for j in range(i + 1, n + 1))
        assert g["count_palindromic_substrings"](s) == pal, s
    assert g["spiral"]([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]
    assert g["topo_order"](2, [(0, 1), (1, 0)]) == []
    dsu = g["DSU"](4)
    assert dsu.union(0, 1) and dsu.union(1, 2) and not dsu.union(0, 2) and dsu.components == 2


def test_numpy_formulas_match_references():
    g = run_sheet("numpy")
    rng = np.random.default_rng(0)
    x = rng.normal(size=(4, 7)) * 30
    ref = torch.tensor(x)
    np.testing.assert_allclose(g["logsumexp"](x), torch.logsumexp(ref, -1).numpy())
    np.testing.assert_allclose(g["log_softmax"](x), torch.log_softmax(ref, -1).numpy(), atol=1e-12)
    y = rng.integers(0, 7, 4)
    np.testing.assert_allclose(g["cross_entropy"](x, y), F.cross_entropy(ref, torch.tensor(y)).item())
    z, t = rng.normal(size=12) * 4, rng.integers(0, 2, 12).astype(float)
    expected = F.binary_cross_entropy_with_logits(torch.tensor(z), torch.tensor(t)).item()
    np.testing.assert_allclose(g["bce_with_logits"](z, t), expected)
    a, b = rng.normal(size=(5, 3)), rng.normal(size=(6, 3))
    np.testing.assert_allclose(g["pairwise_sq_dists"](a, b), ((a[:, None] - b[None]) ** 2).sum(-1), atol=1e-12)
    boxes = np.array([[0, 0, 2, 2], [1, 1, 3, 3]], float)
    np.testing.assert_allclose(g["iou_matrix"](boxes, boxes), [[1, 1 / 7], [1 / 7, 1]])
    w = rng.normal(size=(2, 3))
    np.testing.assert_allclose(g["numerical_grad"](lambda v: float((v ** 3).sum()), w), 3 * w ** 2, atol=1e-6)


def test_pytorch_snippets_match_references():
    g = run_sheet("pytorch")
    torch.manual_seed(0)
    q, k, v = torch.randn(3, 2, 2, 5, 4).unbind(0)
    torch.testing.assert_close(g["attention"](q, k, v, causal=True), F.scaled_dot_product_attention(q, k, v, is_causal=True))
    keep = torch.rand(2, 5) > 0.3
    keep[:, 0] = True
    expected = F.scaled_dot_product_attention(q, k, v, attn_mask=keep[:, None, None, :])  # True = attend
    torch.testing.assert_close(g["attention"](q, k, v, pad_mask=keep), expected)
    logits = torch.tensor([[2.0, 1.0, 0.5, -1.0]])
    draws = {g["sample_next"](logits, top_p=0.8).item() for _ in range(300)}
    assert draws == {0, 1}, draws  # 0.61 < 0.8 <= 0.61 + 0.22
    x = torch.tensor([0.3, 1.7], requires_grad=True)
    g["RoundSTE"].apply(x).sum().backward()
    assert x.grad.tolist() == [1.0, 1.0]
    lrs = [g["warmup_cosine"](s) for s in (0, 99, 100, 550, 1000)]
    assert lrs == pytest.approx([0.01, 1.0, 1.0, 0.55, 0.1])
    batch, labels, mask = next(iter(g["loader"]))
    assert batch.shape == (2, 3) and mask.sum().item() == 4


def test_numpy_vectorized_helpers_match_loops():
    g = run_sheet("numpy")
    rng = np.random.default_rng(1)
    x = rng.normal(size=20)
    for k in (1, 3, 20):
        np.testing.assert_allclose(g["moving_average"](x, k), [x[i:i + k].mean() for i in range(len(x) - k + 1)])
    groups = rng.integers(0, 5, 30)
    values = rng.normal(size=30)
    groups[groups == 3] = 4  # group 3 is empty
    expected = [values[groups == k].mean() if (groups == k).any() else 0.0 for k in range(6)]
    np.testing.assert_allclose(g["group_mean"](values, groups, 6), expected)
    ties = np.array([3, 1, 3, 0, 1])
    assert g["ranks"](ties).tolist() == [3, 1, 4, 0, 2]
    r = rng.normal(size=12)
    gamma = 0.9
    expected = [sum(gamma ** (s - t) * r[s] for s in range(t, len(r))) for t in range(len(r))]
    np.testing.assert_allclose(g["discounted_returns"](r, gamma), expected)


PUZZLES = ("ones", "sum_", "outer", "diag", "eye", "triu", "cumsum", "diff", "vstack", "roll", "flip", "compress",
           "pad_to", "sequence_mask", "bincount", "scatter_add", "flatten", "linspace", "heaviside", "repeat",
           "bucketize")


def test_tensor_puzzles_follow_the_rules():
    source = next(code for code in fences("pytorch") if "def bucketize" in code)
    allowed = {"arange", "where", "max", *PUZZLES}
    seen = []
    for node in ast.parse(source).body:
        assert isinstance(node, ast.FunctionDef), ast.dump(node)[:80]
        if node.name in ("arange", "where"):
            continue
        assert len(node.body) == 1 and isinstance(node.body[0], ast.Return), node.name
        expr = ast.get_source_segment(source, node.body[0].value)
        assert len(expr) < 80, (node.name, len(expr))
        for sub in ast.walk(node.body[0]):
            if isinstance(sub, ast.Call):
                assert isinstance(sub.func, ast.Name) and sub.func.id in allowed, (node.name, ast.unparse(sub))
                assert sub.func.id not in PUZZLES or sub.func.id in seen, f"{node.name} uses a later puzzle"
            assert not isinstance(sub, ast.Attribute) or sub.attr == "shape", (node.name, ast.unparse(sub))
        seen.append(node.name)
    assert seen == list(PUZZLES)


def test_tensor_puzzles_match_torch():
    g = run_sheet("pytorch")
    gen = torch.Generator().manual_seed(0)
    for _ in range(20):
        i, j = (int(n) for n in torch.randint(1, 7, (2,), generator=gen))
        a, b = torch.randint(-5, 6, (i,), generator=gen), torch.randint(-5, 6, (j,), generator=gen)
        m = torch.randint(-5, 6, (i, i), generator=gen)
        eq = torch.testing.assert_close
        eq(g["ones"](i), torch.ones(i, dtype=torch.int64))
        eq(g["sum_"](a), a.sum().reshape(1))
        eq(g["outer"](a, b), torch.outer(a, b))
        eq(g["diag"](m), torch.diagonal(m))
        eq(g["eye"](j), torch.eye(j, dtype=torch.int64))
        eq(g["triu"](j), torch.ones(j, j, dtype=torch.int64).triu())
        eq(g["cumsum"](a), a.cumsum(0))
        eq(g["diff"](a, i), torch.diff(a, prepend=torch.zeros(1, dtype=a.dtype)))
        eq(g["vstack"](a, -a), torch.stack([a, -a]))
        eq(g["roll"](a, i), torch.roll(a, -1))
        eq(g["flip"](a, i), a.flip(0))
        keep = torch.rand(i, generator=gen) > 0.5
        eq(g["compress"](keep, a, i), torch.cat([a[keep], a.new_zeros(i - int(keep.sum()))]))
        eq(g["pad_to"](a, i, j), torch.cat([a, a.new_zeros(max(j - i, 0))])[:j])
        values = torch.randint(-5, 6, (i, j), generator=gen)
        length = torch.randint(0, j + 1, (i,), generator=gen)
        eq(g["sequence_mask"](values, length), values * (torch.arange(j)[None, :] < length[:, None]))
        idx = torch.randint(0, j, (i,), generator=gen)
        eq(g["bincount"](idx, j), torch.bincount(idx, minlength=j))
        eq(g["scatter_add"](a, idx, j), torch.zeros(j, dtype=a.dtype).index_add_(0, idx, a))
        eq(g["flatten"](values, i, j), values.reshape(-1))
        lo, hi = torch.randn(1, generator=gen), torch.randn(1, generator=gen)
        eq(g["linspace"](lo, hi, j), torch.linspace(lo.item(), hi.item(), j))
        x, y = torch.randint(-1, 2, (i,), generator=gen).float(), torch.randn(i, generator=gen)
        eq(g["heaviside"](x, y), torch.heaviside(x, y))
        eq(g["repeat"](a, torch.tensor([j])), a.repeat(j, 1))
        bounds = torch.randint(-5, 6, (j,), generator=gen).sort().values
        eq(g["bucketize"](a, bounds), torch.bucketize(a, bounds, right=True))


def test_nanogpt_style_gpt():
    g = run_sheet("pytorch")
    torch.manual_seed(0)
    cfg = g["GPTConfig"](vocab_size=11, block_size=8, n_layer=2, n_head=2, n_embd=16)
    model = g["GPT"](cfg)
    assert model.wte.weight is model.lm_head.weight
    assert model.h[0].attn.c_proj.weight.std().item() < model.h[0].attn.c_attn.weight.std().item()
    idx = torch.randint(0, 11, (3, 8))
    logits, loss = model(idx, targets=torch.roll(idx, -1, dims=1))
    assert logits.shape == (3, 8, 11) and abs(loss.item() - math.log(11)) < 0.3, loss
    last, none = model(idx)
    assert none is None and last.shape == (3, 1, 11)
    torch.testing.assert_close(last, logits[:, -1:])
    changed = idx.clone()
    changed[:, -1] = (changed[:, -1] + 1) % 11
    torch.testing.assert_close(model(changed, targets=idx)[0][:, :-1], logits[:, :-1])  # causal: the past is unaffected
    out = model.eval().generate(idx[:, :5], max_new_tokens=6, top_k=3)
    assert out.shape == (3, 11) and torch.equal(out[:, :5], idx[:, :5])
    data = torch.arange(100)
    x, y = g["get_batch"](data, 8, 4, generator=torch.Generator().manual_seed(0))
    assert x.shape == (4, 8) and torch.equal(y, x + 1)
    assert math.isfinite(g["estimate_loss"](model, torch.randint(0, 11, (200,)), block_size=8)) and model.training
