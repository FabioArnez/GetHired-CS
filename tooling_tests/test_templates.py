"""The C++ and Rust versions of the templates: cheatsheets/algorithms.<lang>.md and exercises/01_algorithms/*/README.<lang>.md.

Every block compiles, and every function in it is called through the bridge (gymlib/bridge) with random inputs and must
give the same as a Python reference: the Python template of the sheet, or a slow and simple version written here.
"""

from __future__ import annotations

import random
import re
import sys
import types
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations, permutations, product
from pathlib import Path

import pytest

from gymlib import langs
from gymlib import lessons as ls
from gymlib.bridge import Answer, program

REPO = Path(__file__).resolve().parent.parent
SHEETS = REPO / "cheatsheets"
GUIDES = sorted((REPO / "exercises" / "01_algorithms").glob("*/README.md"))


def fences(path: Path, lang: str) -> list[tuple[list[str], str]]:
    return [(info[1:], code) for info, code in ls.fences(path.read_text()) if info and info[0] == lang]


def names_in(code: str, lang: str) -> set[str]:
    """The functions and classes that a block defines for its reader."""
    if lang == "rust":
        return set(re.findall(r"^pub (?:fn|struct) (\w+)", code, re.M))
    found = set(re.findall(r"^(?:class|struct) (\w+)", code, re.M))
    return found | set(re.findall(r"^(?!return|else|using)\w[\w<>:, *]*?[ *&](\w+)\((?=.*\{)", code, re.M))


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    """build(lang, code, spec): the functions of `spec` (Python source) as written in `code`, ready to be called."""
    made = {}

    def make(lang: str, code: str, spec: str):
        try:
            langs.compiler(lang)
        except langs.ToolchainError as exc:
            pytest.skip(str(exc))
        if (lang, code) not in made:
            folder = tmp_path_factory.mktemp("templates")
            source = folder / f"templates{langs.LANGS[lang].ext}"
            source.write_text(code)
            # the bridge calls what stands around a SOLUTION marker
            spec = re.sub(r"^((?:def|class) .*:)$", r"\1\n    # >>> SOLUTION", spec, flags=re.M)
            python = types.ModuleType("templates_spec")
            sys.modules["templates_spec"] = python
            python.__dict__.update(ListNode=ListNode, TreeNode=TreeNode)
            made[lang, code] = Answer(source, lang, python, spec).module()
        return made[lang, code]

    return make


@dataclass(eq=False)
class ListNode:
    val: int = 0
    next: ListNode | None = None


@dataclass(eq=False)
class TreeNode:
    val: int = 0
    left: TreeNode | None = None
    right: TreeNode | None = None


def linked(xs) -> ListNode | None:
    head = None
    for x in reversed(xs):
        head = ListNode(x, head)
    return head


def values(head) -> list[int]:
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def tree(xs, rng) -> TreeNode | None:
    """A binary tree of random shape whose inorder is xs."""
    if not xs:
        return None
    k = rng.randrange(len(xs))
    return TreeNode(xs[k], tree(xs[:k], rng), tree(xs[k + 1 :], rng))


def nodes_of(root) -> list[TreeNode]:
    return [root, *nodes_of(root.left), *nodes_of(root.right)] if root else []


def python_sheet() -> types.SimpleNamespace:
    space: dict = {"__name__": "templates_sheet"}
    sys.modules["templates_sheet"] = types.ModuleType("templates_sheet")
    for _, code in fences(SHEETS / "algorithms.md", "python"):
        exec(compile("from __future__ import annotations\n" + code, "algorithms.md", "exec"), space)
    return types.SimpleNamespace(**space)


PY = python_sheet()

# ----------------------------------------------------------------------------- what is called, and what it must give

# The names and arguments of the functions of each section (as the bridge needs them), in the shape that suits C++ and Rust.
SHEET = {
    "Hashing": """
def two_sum(nums, target) -> list:
def count_subarrays_with_sum(nums, k) -> int:
def group_anagrams(words) -> list:
""",
    "Two pointers": """
def pair_with_sum(a, target) -> tuple | None:
def dedupe_sorted_in_place(a) -> int:
""",
    "Sliding window": """
def longest_without_repeats(s) -> int:
def shortest_with_sum_at_least(a, target) -> int:
def max_sum_of_size_k(a, k) -> int:
def window_maxima(a, k) -> list:
""",
    "Stack": """
def valid_brackets(s) -> bool:
def days_until_warmer(temps) -> list:
""",
    "Binary search": """
def first_true(lo, hi, ok) -> int:
def lower_bound_index(a, x) -> int:
def min_eating_speed(piles, h) -> int:
def index_of(a, x) -> int | None:
""",
    "Linked lists": """
def reverse_list(head) -> ListNode | None:
def middle(head) -> ListNode | None:
def has_cycle(head) -> bool:
def merge_sorted(a, b) -> ListNode | None:
def remove_nth_from_end(head, n) -> ListNode | None:
""",
    "Trees": """
def height(node) -> int:
def levels(root) -> list:
def is_bst(node, lo, hi) -> bool:
def inorder(root) -> list:
def lowest_common_ancestor(root, p, q) -> TreeNode | None:
""",
    "Heaps": """
def k_largest(nums, k) -> list:
def merge_k_sorted(lists) -> list:
class RunningMedian:
    def add(self, x) -> None: ...
    def median(self) -> float: ...
""",
    "Intervals": """
def merge_intervals(intervals) -> list:
def rooms_needed(intervals) -> int:
def intersections(a, b) -> list:
""",
    "Graphs": """
def adjacency(n, edges, directed) -> list:
def bfs_distances(adj, sources) -> list:
def count_islands(grid) -> int:
def topo_order(n, edges) -> list:
def dijkstra(adj, src) -> list:
class DSU:
    def __init__(self, n) -> None: ...
    def find(self, x) -> int: ...
    def join(self, a, b) -> bool: ...
""",
    "Backtracking": """
def subsets(nums) -> list:
def permutations(nums) -> list:
def combination_sum(cands, target) -> list:
""",
    "Dynamic programming": """
def climb(n) -> int:
def rob(nums) -> int:
def lcs(a, b) -> int:
def edit_distance(a, b) -> int:
def knapsack_01(weights, values, capacity) -> int:
def min_coins(coins, amount) -> int | None:
def count_coin_combinations(coins, amount) -> int:
def lis_length(nums) -> int:
def word_break(s, words) -> bool:
def count_palindromic_substrings(s) -> int:
""",
    "Greedy, trie, matrix, bits": """
def max_subarray(nums) -> int:
def can_jump(nums) -> bool:
class Trie:
    def insert(self, word) -> None: ...
    def search(self, word) -> bool: ...
    def starts_with(self, prefix) -> bool: ...
def rotate_in_place(m) -> None:
def spiral(m) -> list:
def count_bits(n) -> list:
""",
}


def spec_source(spec: str) -> str:
    """Bodies for the bare `def` lines."""
    return re.sub(r"^(def .*:)$", r"\1\n    ...", spec.strip(), flags=re.M)


def same(got, want, what: str, *inputs) -> None:
    assert got == want, f"{what}({', '.join(map(repr, inputs))}) gave {got!r}, expected {want!r}"


def none_as(x, missing):
    return missing if x is None else x


def random_graph(rng, n, most=10):
    return [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, most))]


def distances_by_rounds(adj, sources) -> list:
    """Shortest distances over (v, weight) lists by repeated relaxation; None: not reached."""
    dist = [0 if u in sources else None for u in range(len(adj))]
    for _ in adj:
        for u, out in enumerate(adj):
            for v, w in out:
                if dist[u] is not None and (dist[v] is None or dist[u] + w < dist[v]):
                    dist[v] = dist[u] + w
    return dist


def check_hashing(m, rng, lang):
    nums = [rng.randint(-4, 4) for _ in range(rng.randint(0, 8))]
    k = rng.randint(-5, 5)
    if "two_sum" in vars(m):
        same(list(m.two_sum(nums, k)), PY.two_sum(nums, k), "two_sum", nums, k)
    same(m.count_subarrays_with_sum(nums, k), PY.count_subarrays_with_sum(nums, k), "count_subarrays_with_sum", nums, k)
    words = ["".join(rng.choices("ab", k=rng.randint(0, 3))) for _ in range(6)]
    same(sorted(map(sorted, m.group_anagrams(words))), sorted(map(sorted, PY.group_anagrams(words))), "group_anagrams", words)


def check_two_pointers(m, rng, lang):
    a = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 7)))
    t = rng.randint(-10, 10)
    same(m.pair_with_sum(a, t), PY.pair_with_sum(a, t), "pair_with_sum", a, t)
    if "dedupe_sorted_in_place" in vars(m):
        b = a[:]
        n = m.dedupe_sorted_in_place(b)
        same(n, len(set(a)), "dedupe_sorted_in_place", a)
        if lang == "rust":  # in C++ the bridge gives back changed arguments only of functions that return nothing
            same(b[:n], sorted(set(a)), "dedupe_sorted_in_place", a)


def check_windows(m, rng, lang):
    s = "".join(rng.choices("abcd", k=rng.randint(0, 9)))
    a = [rng.randint(1, 6) for _ in range(rng.randint(1, 9))]
    t, k = rng.randint(1, 20), rng.randint(1, len(a))
    if "longest_without_repeats" in vars(m):
        same(m.longest_without_repeats(s), PY.longest_without_repeats(s), "longest_without_repeats", s)
        same(m.shortest_with_sum_at_least(a, t), PY.shortest_with_sum_at_least(a, t), "shortest_with_sum_at_least", a, t)
        same(m.max_sum_of_size_k(a, k), max(sum(a[i : i + k]) for i in range(len(a) - k + 1)), "max_sum_of_size_k", a, k)
    same(m.window_maxima(a, k), [max(a[i : i + k]) for i in range(len(a) - k + 1)], "window_maxima", a, k)


def check_stack(m, rng, lang):
    s = "".join(rng.choices("()[]{}", k=rng.choice([0, 2, 4, 6])))
    short = s
    while any(p in short for p in ("()", "[]", "{}")):
        short = short.replace("()", "").replace("[]", "").replace("{}", "")
    same(m.valid_brackets(s), not short, "valid_brackets", s)
    t = [rng.randint(0, 6) for _ in range(rng.randint(0, 8))]
    want = [next((j - i for j in range(i + 1, len(t)) if t[j] > t[i]), 0) for i in range(len(t))]
    same(m.days_until_warmer(t), want, "days_until_warmer", t)


def check_search(m, rng, lang):
    a = sorted(rng.sample(range(-9, 10), rng.randint(0, 8)))
    x, at = rng.randint(-10, 10), rng.randint(0, 9)
    same(m.first_true(0, 8, lambda i: i >= at), min(at, 8), "first_true", at)
    same(none_as(m.index_of(a, x), -1), a.index(x) if x in a else -1, "index_of", a, x)
    if "lower_bound_index" in vars(m):
        same(m.lower_bound_index(a, x), sum(y < x for y in a), "lower_bound_index", a, x)
        piles = [rng.randint(1, 12) for _ in range(rng.randint(1, 5))]
        h = rng.randint(len(piles), 20)
        same(m.min_eating_speed(piles, h), PY.min_eating_speed(piles, h), "min_eating_speed", piles, h)


def check_lists(m, rng, lang):
    xs = [rng.randint(0, 9) for _ in range(rng.randint(0, 7))]
    same(values(m.reverse_list(linked(xs))), xs[::-1], "reverse_list", xs)
    same(values(m.middle(linked(xs))), xs[len(xs) // 2 :], "middle", xs)
    head, last = linked(xs), None
    node = head
    while node:
        last, node = node, node.next
    if head and rng.random() < 0.5:
        node = head
        for _ in range(rng.randrange(len(xs))):
            node = node.next
        last.next = node
        same(m.has_cycle(head), True, "has_cycle", xs)
    else:
        same(m.has_cycle(head), False, "has_cycle", xs)
    if "merge_sorted" in vars(m):
        a, b = sorted(xs), sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 5)))
        same(values(m.merge_sorted(linked(a), linked(b))), sorted(a + b), "merge_sorted", a, b)
        if xs:
            n = rng.randint(1, len(xs))
            same(values(m.remove_nth_from_end(linked(xs), n)), xs[: len(xs) - n] + xs[len(xs) - n + 1 :], "remove_nth_from_end", xs, n)


def check_trees(m, rng, lang):
    xs = rng.sample(range(20), rng.randint(0, 7))
    if rng.random() < 0.6:
        xs.sort()
    root = tree(xs, rng)
    if "height" in vars(m):
        same(m.height(root), PY.height(root), "height", xs)
    same(m.levels(root), PY.levels(root), "levels", xs)
    same(m.is_bst(root, -(2**40), 2**40), xs == sorted(xs), "is_bst", xs)
    same(m.inorder(root), xs, "inorder", xs)
    if "lowest_common_ancestor" in vars(m) and len(xs) > 1:
        p, q = rng.sample(nodes_of(root), 2)
        want = PY.lowest_common_ancestor(root, p, q).val
        got = m.lowest_common_ancestor(root, p.val, q.val) if lang == "rust" else m.lowest_common_ancestor(root, p, q)
        same(got.val, want, "lowest_common_ancestor", xs, p.val, q.val)


def check_heaps(m, rng, lang):
    nums = [rng.randint(-9, 9) for _ in range(rng.randint(1, 9))]
    k = rng.randint(1, len(nums))
    same(sorted(m.k_largest(nums, k)), sorted(nums)[-k:], "k_largest", nums, k)
    if "merge_k_sorted" in vars(m):
        same(m.k_largest(nums, k), sorted(nums)[::-1][:k], "k_largest", nums, k)
        lists = [sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(0, 4))]
        same(m.merge_k_sorted(lists), sorted(x for lst in lists for x in lst), "merge_k_sorted", lists)
    r = m.RunningMedian()
    for i, x in enumerate(nums, 1):
        r.add(x)
        s = sorted(nums[:i])
        same(r.median(), (s[(i - 1) // 2] + s[i // 2]) / 2, "RunningMedian.median", nums[:i])


def check_intervals(m, rng, lang):
    def some():
        return [[a, a + rng.randint(1, 4)] for a in (rng.randint(0, 12) for _ in range(rng.randint(0, 6)))]

    a = some()
    same([list(x) for x in m.merge_intervals(a)], PY.merge_intervals(a), "merge_intervals", a)
    same(m.rooms_needed(a), PY.rooms_needed(a), "rooms_needed", a)
    a, b = PY.merge_intervals(some()), PY.merge_intervals(some())
    same([list(x) for x in m.intersections(a, b)], PY.intersections(a, b), "intersections", a, b)


def check_dsu(d, n, edges):
    groups = [{i} for i in range(n)]
    for a, b in edges:
        same(d.join(a, b), groups[a] is not groups[b], "join", edges, a, b)
        if groups[a] is not groups[b]:
            groups[a] |= groups[b]
            for x in groups[a]:
                groups[x] = groups[a]
    for a, b in combinations(range(n), 2):
        same(d.find(a) == d.find(b), groups[a] is groups[b], "find", edges, a, b)


def check_topo(m, n, edges):
    edges = [(u, v) for u, v in edges if u != v]
    order = m.topo_order(n, edges)
    possible = any(all(p.index(u) < p.index(v) for u, v in edges) for p in permutations(range(n)))
    same(sorted(order), list(range(n)) if possible else [], "topo_order", n, edges)
    assert not possible or all(order.index(u) < order.index(v) for u, v in edges), (order, edges)


def check_graphs(m, rng, lang):
    n = rng.randint(1, 5)
    edges = random_graph(rng, n)
    for directed in (True, False):
        want = [[v for a, b in edges for u, v in ([(a, b)] if directed else [(a, b), (b, a)]) if u == x] for x in range(n)]
        same(m.adjacency(n, edges, directed), want, "adjacency", n, edges, directed)
    adj = [[b for a, b in edges if a == u] for u in range(n)]
    sources = rng.sample(range(n), rng.randint(1, n))
    got = [None if d == -1 else d for d in m.bfs_distances(adj, sources)]
    same(got, distances_by_rounds([[(v, 1) for v in out] for out in adj], sources), "bfs_distances", adj, sources)
    grid = [[rng.choice("01") for _ in range(4)] for _ in range(4)]
    same(m.count_islands(grid), PY.count_islands(grid), "count_islands", grid)
    check_topo(m, n, edges)
    weighted = [[(v, rng.randint(0, 6)) for v in out] for out in adj]
    got = [None if d == 2**63 - 1 else d for d in m.dijkstra(weighted, 0)]
    same(got, distances_by_rounds(weighted, [0]), "dijkstra", weighted)
    check_dsu(m.DSU(n), n, edges)


def check_backtracking(m, rng, lang):
    nums = rng.sample(range(1, 9), rng.randint(0, 4))
    same(sorted(map(sorted, m.subsets(nums))), sorted(sorted(c) for k in range(len(nums) + 1) for c in combinations(nums, k)), "subsets", nums)
    same(sorted(m.permutations(nums)), sorted(map(list, permutations(nums))), "permutations", nums)
    t = rng.randint(1, 10)
    same(sorted(m.combination_sum(nums, t)), sorted(PY.combination_sum(nums, t)), "combination_sum", nums, t)


def check_dp(m, rng, lang):
    n = rng.randint(0, 40)
    same(m.climb(n), PY.climb(n), "climb", n)
    nums = [rng.randint(0, 9) for _ in range(rng.randint(0, 9))]
    same(m.rob(nums), PY.rob(nums), "rob", nums)
    same(m.lis_length(nums), PY.lis_length(nums), "lis_length", nums)
    a, b = ("".join(rng.choices("abc", k=rng.randint(0, 6))) for _ in range(2))
    same(m.lcs(a, b), PY.lcs(a, b), "lcs", a, b)
    same(m.edit_distance(a, b), PY.edit_distance(a, b), "edit_distance", a, b)
    same(m.count_palindromic_substrings(a), PY.count_palindromic_substrings(a), "count_palindromic_substrings", a)
    words = ["".join(rng.choices("abc", k=rng.randint(1, 3))) for _ in range(3)]
    same(m.word_break(a, words), PY.word_break(a, words), "word_break", a, words)
    items = [(rng.randint(1, 5), rng.randint(0, 9)) for _ in range(rng.randint(0, 5))]
    w, v, cap = [x for x, _ in items], [y for _, y in items], rng.randint(0, 12)
    same(m.knapsack_01(w, v, cap), PY.knapsack_01(w, v, cap), "knapsack_01", w, v, cap)
    coins = rng.sample(range(1, 8), rng.randint(1, 3))
    same(none_as(m.min_coins(coins, cap), -1), PY.min_coins(coins, cap), "min_coins", coins, cap)
    same(m.count_coin_combinations(coins, cap), PY.count_coin_combinations(coins, cap), "count_coin_combinations", coins, cap)


def check_greedy(m, rng, lang):
    nums = [rng.randint(-6, 6) for _ in range(rng.randint(1, 8))]
    same(m.max_subarray(nums), max(sum(nums[i:j]) for i in range(len(nums)) for j in range(i + 1, len(nums) + 1)), "max_subarray", nums)
    jumps = [rng.randint(0, 2) for _ in range(rng.randint(1, 6))]
    same(m.can_jump(jumps), PY.can_jump(jumps), "can_jump", jumps)
    words = ["".join(rng.choices("ab", k=rng.randint(1, 3))) for _ in range(3)]
    t = m.Trie()
    for w in words:
        t.insert(w)
    for q in ("".join(p) for k in range(1, 4) for p in product("ab", repeat=k)):
        same(t.search(q), q in words, "Trie.search", words, q)
        same(t.starts_with(q), any(w.startswith(q) for w in words), "Trie.starts_with", words, q)
    n, cols = rng.randint(1, 4), rng.randint(1, 4)
    square = [[rng.randint(0, 9) for _ in range(n)] for _ in range(n)]
    turned = [row[:] for row in square]
    m.rotate_in_place(turned)
    same(turned, [list(r) for r in zip(*square[::-1])], "rotate_in_place", square)
    grid = [[rng.randint(0, 9) for _ in range(cols)] for _ in range(n)]
    same(m.spiral(grid), PY.spiral(grid), "spiral", grid)
    k = rng.randint(0, 40)
    same(m.count_bits(k), [x.bit_count() for x in range(k + 1)], "count_bits", k)


SHEET_CHECKS = dict(zip(SHEET, (
    check_hashing, check_two_pointers, check_windows, check_stack, check_search, check_lists, check_trees,
    check_heaps, check_intervals, check_graphs, check_backtracking, check_dp, check_greedy,
)))


@pytest.mark.parametrize("section", SHEET)
@pytest.mark.parametrize("lang", langs.COMPILED)
def test_the_templates_of_the_sheet(build, lang, section):
    blocks = [code for _, code in fences(SHEETS / f"algorithms.{lang}.md", lang)]
    pairs = dict(zip(["Imports", *SHEET], blocks, strict=True))
    code = pairs[section]
    spec = spec_source(SHEET[section])
    listed = set(re.findall(r"^(?:def|class) (\w+)", spec, re.M))
    assert names_in(code, lang) == listed, "every function of the block is checked, and no other"
    m = build(lang, (pairs["Imports"] + "\n" if lang == "rust" else "") + code, spec)
    rng = random.Random(7)
    for _ in range(120):
        SHEET_CHECKS[section](m, rng, lang)


# ----------------------------------------------------------------------------- the pattern guides


def guide_arrays(m, rng, lang):
    nums = [rng.randint(-4, 4) for _ in range(rng.randint(0, 7))]
    same(m.has_repeat(nums), len(set(nums)) < len(nums), "has_repeat", nums)
    same(m.count_values(nums), dict(Counter(nums)), "count_values", nums)
    got = [sorted(b) for b in m.values_by_count(nums)]
    same(got, [sorted(v for v, c in Counter(nums).items() if c == k) for k in range(len(nums) + 1)], "values_by_count", nums)
    check_hashing(m, rng, lang)


def guide_pairs(m, rng, lang):
    a = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 7)))
    t = rng.randint(-10, 10)
    same(tuple(m.pair_with_sum(a, t) or ()), PY.pair_with_sum(a, t) or (), "pair_with_sum", a, t)


def guide_keep(m, rng, lang):
    a = [rng.randint(-5, 5) for _ in range(rng.randint(0, 7))]
    b, want = a[:], [x for x in a if x > 0]
    n = m.keep_in_place(b, lambda x: x > 0)
    same(b if lang == "rust" else n, want if lang == "rust" else len(want), "keep_in_place", a)


def guide_brackets(m, rng, lang):
    s = "".join(rng.choices("()[]{}", k=rng.choice([0, 2, 4])))
    same(m.valid_brackets(s), PY.valid_brackets(s), "valid_brackets", s)


def guide_warmer(m, rng, lang):
    t = [rng.randint(0, 6) for _ in range(rng.randint(0, 8))]
    same(m.days_until_warmer(t), PY.days_until_warmer(t), "days_until_warmer", t)


def guide_index(m, rng, lang):
    a, x = sorted(rng.sample(range(-9, 10), rng.randint(0, 8))), rng.randint(-10, 10)
    same(none_as(m.index_of(a, x), -1), PY.index_of(a, x), "index_of", a, x)


def guide_first_true(m, rng, lang):
    at = rng.randint(0, 9)
    same(m.first_true(0, 8, lambda i: i >= at), min(at, 8), "first_true", at)


def guide_from_values(m, rng, lang):
    xs = [rng.randint(0, 9) for _ in range(rng.randint(0, 6))]
    same(values(m.from_values(xs)), xs, "from_values", xs)


def guide_reverse(m, rng, lang):
    xs = [rng.randint(0, 9) for _ in range(rng.randint(0, 6))]
    same(values(m.reverse_list(linked(xs))), xs[::-1], "reverse_list", xs)


def guide_middle(m, rng, lang):
    xs = [rng.randint(0, 9) for _ in range(rng.randint(0, 6))]
    got = m.middle(linked(xs))
    same(got if lang == "rust" else values(got)[0] if got else None, xs[len(xs) // 2] if xs else None, "middle", xs)
    if lang == "cpp" and xs:
        head = last = linked(xs)
        while last.next:
            last = last.next
        last.next = head
        same(m.middle(head), None, "middle of a cycle", xs)


def some_tree(rng):
    xs = rng.sample(range(20), rng.randint(0, 7))
    if rng.random() < 0.6:
        xs.sort()
    return tree(xs, rng), xs


def guide_diameter(m, rng, lang):
    root, xs = some_tree(rng)
    want = max((PY.height(x.left) + PY.height(x.right) for x in nodes_of(root)), default=0)
    same(m.diameter(root), want, "diameter", xs)


def guide_bst(m, rng, lang):
    root, xs = some_tree(rng)
    same(m.valid_bst(root), xs == sorted(xs), "valid_bst", xs)
    for x in (-(2**31), 2**31 - 1):
        same(m.valid_bst(TreeNode(x)), True, "valid_bst", x)


def guide_levels(m, rng, lang):
    root, xs = some_tree(rng)
    same(m.level_order(root), PY.levels(root), "level_order", xs)


def guide_inorder(m, rng, lang):
    root, xs = some_tree(rng)
    same(m.inorder(root), xs, "inorder", xs)


def guide_heap_operations(m, rng, lang):
    m.heap_operations([5, 1, 4, 2], 2)


def guide_largest(m, rng, lang):
    nums = [rng.randint(-9, 9) for _ in range(rng.randint(1, 9))]
    k = rng.randint(1, len(nums))
    same(sorted(m.k_largest(nums, k)), sorted(nums)[-k:], "k_largest", nums, k)


def guide_median(m, rng, lang):
    nums, r = [], m.RunningMedian()
    for _ in range(rng.randint(1, 8)):
        nums.append(rng.randint(-9, 9))
        r.add(nums[-1])
        s = sorted(nums)
        same(r.median(), (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2, "median", nums)


def some_intervals(rng):
    return [[a, a + rng.randint(1, 4)] for a in (rng.randint(0, 12) for _ in range(rng.randint(0, 6)))]


def guide_merge(m, rng, lang):
    a = some_intervals(rng)
    same(m.merge_intervals(a), PY.merge_intervals(a), "merge_intervals", a)


def guide_intersections(m, rng, lang):
    a, b = PY.merge_intervals(some_intervals(rng)), PY.merge_intervals(some_intervals(rng))
    same(m.intersections(a, b), PY.intersections(a, b), "intersections", a, b)


def guide_rooms(m, rng, lang):
    a = some_intervals(rng)
    same(m.rooms_needed(a), PY.rooms_needed(a), "rooms_needed", a)


def guide_build_graph(m, rng, lang):
    n = rng.randint(1, 5)
    edges = random_graph(rng, n)
    adj = PY.adjacency(edges)
    same(m.build_graph(n, edges), [adj[u] for u in range(n)], "build_graph", n, edges)
    r, c = rng.randrange(3), rng.randrange(4)
    want = [(x, y) for x in range(3) for y in range(4) if abs(x - r) + abs(y - c) == 1]
    same(sorted(map(tuple, m.neighbours(r, c, 3, 4))), want, "neighbours", r, c)


def guide_flood(m, rng, lang):
    grid = [[rng.choice("011") for _ in range(4)] for _ in range(3)]
    grid[1][1] = "1"
    want, size = {(1, 1)}, 0
    while len(want) > size:
        size = len(want)
        want |= {(r, c) for r in range(3) for c in range(4) if grid[r][c] == "1" and any(abs(r - x) + abs(c - y) == 1 for x, y in want)}
    same(m.flood_fill(grid, 1, 1), [[(r, c) in want for c in range(4)] for r in range(3)], "flood_fill", grid)


def random_adjacency(rng):
    n = rng.randint(1, 5)
    edges = random_graph(rng, n)
    return n, edges, [[b for a, b in edges if a == u] for u in range(n)]


def guide_bfs(m, rng, lang):
    n, _, adj = random_adjacency(rng)
    goal = rng.randrange(n)
    want = distances_by_rounds([[(v, 1) for v in out] for out in adj], [0])[goal]
    same(none_as(m.bfs(adj, 0, goal), -1), none_as(want, -1), "bfs", adj, goal)


def guide_topo(m, rng, lang):
    n, edges, _ = random_adjacency(rng)
    check_topo(types.SimpleNamespace(topo_order=lambda n, e: m.topo_order(n, e) or []), n, edges)


def guide_cycle(m, rng, lang):
    n, edges, adj = random_adjacency(rng)
    same(m.has_cycle(adj), not PY.topo_order(n, edges), "has_cycle", adj)


def guide_dijkstra(m, rng, lang):
    _, _, adj = random_adjacency(rng)
    weighted = [[(v, rng.randint(0, 6)) for v in out] for out in adj]
    got = [None if d == -1 else d for d in m.dijkstra(weighted, 0)]
    same(got, distances_by_rounds(weighted, [0]), "dijkstra", weighted)


def guide_dsu(m, rng, lang):
    n, edges, _ = random_adjacency(rng)
    check_dsu(m.DSU(n), n, edges)


def guide_path_sum(m, rng, lang):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    grid = [[rng.randint(0, 9) for _ in range(cols)] for _ in range(rows)]

    @cache
    def best(r, c):
        before = [best(*p) for p in ((r - 1, c), (r, c - 1)) if min(p) >= 0]
        return grid[r][c] + min(before, default=0)

    same(m.min_path_sum(grid), best(rows - 1, cols - 1), "min_path_sum", grid)


def guide_sums(m, rng, lang):
    items, target = [rng.randint(1, 6) for _ in range(rng.randint(0, 4))], rng.randint(0, 12)
    once = {sum(c) for k in range(len(items) + 1) for c in combinations(items, k)}
    many = {0}
    for _ in range(target):
        many |= {s + x for s in many for x in items if s + x <= target}
    same(m.sums_once(items, target), [s in once for s in range(target + 1)], "sums_once", items, target)
    same(m.sums_with_reuse(items, target), [s in many for s in range(target + 1)], "sums_with_reuse", items, target)


def guide_coins(m, rng, lang):
    coins, amount = rng.sample(range(1, 6), rng.randint(1, 3)), rng.randint(0, 9)

    def orders(a):
        return 1 if a == 0 else sum(orders(a - c) for c in coins if c <= a)

    same(m.count_multisets(coins, amount), PY.count_coin_combinations(coins, amount), "count_multisets", coins, amount)
    same(m.count_orders(coins, amount), orders(amount), "count_orders", coins, amount)


def guide_kadane(m, rng, lang):
    nums = [rng.randint(-6, 6) for _ in range(rng.randint(1, 8))]
    same(m.max_subarray(nums), PY.max_subarray(nums), "max_subarray", nums)


NODE = "ListNode | None"
MEDIAN = "class RunningMedian:\n    def add(self, x) -> None: ...\n    def median(self) -> float: ..."
SETS = "class DSU:\n    def __init__(self, n) -> None: ...\n    def find(self, x) -> int: ...\n    def join(self, a, b) -> bool: ..."
PATH_SUM = ("def min_path_sum(grid) -> int:", guide_path_sum)
# For each block of a guide that can be called: its names and arguments, and the check. Blocks tagged `part` have None.
GUIDE = {
    "01": [("""def has_repeat(nums) -> bool:
def two_sum(nums, target) -> list:
def count_values(nums) -> dict:
def group_anagrams(words) -> list:
def count_subarrays_with_sum(nums, k) -> int:
def values_by_count(nums) -> list:""", guide_arrays)],
    "02": [("def pair_with_sum(a, target) -> list | None:", guide_pairs), ("def keep_in_place(a, keep) -> int | None:", guide_keep)],
    "03": [None, None, ("def window_maxima(a, k) -> list:", check_windows)],
    "04": [("def valid_brackets(s) -> bool:", guide_brackets), ("def days_until_warmer(a) -> list:", guide_warmer)],
    "05": [("def index_of(nums, target) -> int | None:", guide_index), ("def first_true(lo, hi, pred) -> int:", guide_first_true)],
    "06": [None, (f"def from_values(values) -> {NODE}:", guide_from_values), (f"def reverse_list(head) -> {NODE}:", guide_reverse), (f"def middle(head) -> {NODE}:", guide_middle)],
    "07": [None, None, ("def diameter(root) -> int:", guide_diameter), ("def valid_bst(root) -> bool:", guide_bst),
           ("def level_order(root) -> list:", guide_levels), ("def inorder(root) -> list:", guide_inorder)],
    "08": [("def heap_operations(items, k) -> None:", guide_heap_operations), ("def k_largest(nums, k) -> list:", guide_largest), (MEDIAN, guide_median)],
    "09": [("def merge_intervals(intervals) -> list:", guide_merge), None, ("def intersections(a, b) -> list:", guide_intersections), ("def rooms_needed(intervals) -> int:", guide_rooms)],
    "10": [("def build_graph(n, edges) -> list:\ndef neighbours(r, c, rows, cols) -> list:", guide_build_graph), ("def flood_fill(grid, r0, c0) -> list:", guide_flood),
           ("def bfs(graph, start, target) -> int | None:", guide_bfs), ("def topo_order(n, edges) -> list | None:", guide_topo),
           ("def has_cycle(graph) -> bool:", guide_cycle), ("def dijkstra(graph, src) -> list:", guide_dijkstra), (SETS, guide_dsu)],
    "11": [None],
    "12": [PATH_SUM, PATH_SUM, PATH_SUM, PATH_SUM, ("def sums_once(items, target) -> list:\ndef sums_with_reuse(items, target) -> list:", guide_sums),
           ("def count_multisets(coins, amount) -> int:\ndef count_orders(coins, amount) -> int:", guide_coins), None, None, None],
    "13": [("def max_subarray(nums) -> int:", guide_kadane), "compiles"],  # its second block passes nodes of its own
}
BLOCKS = [(g.parent.name, n) for g in GUIDES for n in range(len(GUIDE[g.parent.name[:2]]))]


@pytest.mark.parametrize("guide", GUIDES, ids=lambda g: g.parent.name)
@pytest.mark.parametrize("lang", langs.COMPILED)
def test_a_guide_has_every_block_in_every_language(guide, lang):
    """The blocks are paired by their order, so the numbers must agree."""
    blocks = fences(guide.with_name(f"README.{lang}.md"), lang)
    assert len(blocks) == len(fences(guide, "python")) == len(GUIDE[guide.parent.name[:2]])
    for (info, code), listed in zip(blocks, GUIDE[guide.parent.name[:2]]):
        assert ("part" in info) == (listed is None), f"only skeletons are tagged `part`:\n{code}"


@pytest.mark.parametrize("group, n", BLOCKS)
@pytest.mark.parametrize("lang", langs.COMPILED)
def test_the_templates_of_the_guides(build, lang, group, n):
    listed = GUIDE[group[:2]][n]
    if listed is None:
        pytest.skip("a skeleton")
    _, code = fences(REPO / "exercises" / "01_algorithms" / group / f"README.{lang}.md", lang)[n]
    if listed == "compiles":
        try:
            assert program.fence_problem(code, lang, []) is None
        except langs.ToolchainError as exc:
            pytest.skip(str(exc))
        return
    spec, check = listed
    m = build(lang, code, spec_source(spec))
    rng = random.Random(3)
    for _ in range(80):
        check(m, rng, lang)


# ----------------------------------------------------------------------------- the choice of words in solution files


def test_the_wording_of_a_solution_file_is_whole_in_every_language():
    """`gym.py solution` shows the file itself, so a choice of words must not be cut at its ` :: ` by a line end."""
    import ast

    from gymlib.catalog import load_catalog

    wrong = []
    for ex in load_catalog()[0]:
        for k in ex.languages():
            v = ex.in_lang(k)
            wrong += [f"{v.id}: {x[:80]!r}" for x in [v.docstring(), *v.hints()] if "{{" in x or "}}" in x or " :: " in x]
        shown = ast.parse(ex.solution_source()).body
        hints = next((ast.literal_eval(n.value) for n in shown if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "HINTS"), [])
        wrong += [f"{ex.id}: the file shows {a[-90:]!r}" for a, b in zip(hints, ex.hints()) if a != b]
    assert not wrong, "\n".join(wrong)
