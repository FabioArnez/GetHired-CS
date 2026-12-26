import random
import time
from collections import deque

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def is_spanning_tree(n, edges):
    adj = [[] for _ in range(n + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen, queue = {1}, deque([1])
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return len(edges) == n - 1 and len(seen) == n


def brute_redundant(edges):
    """Reference: try removing each edge, from last to first; keep the first that leaves a tree."""
    n = len(edges)
    for i in reversed(range(n)):
        if is_spanning_tree(n, edges[:i] + edges[i + 1 :]):
            return edges[i]
    raise AssertionError("test bug: no redundant edge")


def check(edges, want=None):
    if want is None:
        want = brute_redundant(edges)
    got = m.find_redundant_connection([list(e) for e in edges])
    assert list(got) == list(want), f"find_redundant_connection({edges}) = {got}, expected {want}"


def random_instance(rng, n):
    """A random tree on 1..n plus one extra edge; shuffled order and orientation."""
    edges, present = [], set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.append([u, v])
        present.add((u, v))
    while True:
        u, v = sorted(rng.sample(range(1, n + 1), 2))
        if (u, v) not in present:
            edges.append([u, v])
            break
    rng.shuffle(edges)
    return [e if rng.random() < 0.5 else e[::-1] for e in edges]


def test_examples():
    check([[1, 2], [1, 3], [2, 3]], [2, 3])
    check([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]], [1, 4])


def test_answer_is_the_last_cycle_edge():
    check([[2, 3], [1, 2], [1, 3]], [1, 3])
    check([[1, 3], [2, 3], [1, 2]], [1, 2])
    check([[1, 4], [3, 4], [1, 3], [1, 2], [4, 5]], [1, 3])


def test_orientation_is_kept():
    check([[3, 1], [2, 1], [3, 2]], [3, 2])


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        check(random_instance(rng, rng.randint(3, 15)))


def test_large_paths_are_fast():
    # Two long paths 1-2-...-n closed into a cycle by a last edge [1, n], written in both
    # orientations. Naive unions build a chain of depth ~n: a recursive find overflows.
    n = 100_000
    for path in ([[i, i + 1] for i in range(1, n)], [[i + 1, i] for i in range(1, n)]):
        edges = path + [[1, n]]
        start = time.perf_counter()
        got = m.find_redundant_connection([list(e) for e in edges])
        elapsed = time.perf_counter() - start
        assert list(got) == [1, n], f"on a path of {n} nodes closed by [1, {n}], got {got}"
        assert elapsed < 1.0, f"took {elapsed:.2f}s for n = {n}; union-find needs ~0.1s"


def test_cycle_at_the_start_is_fast():
    # The answer is the third edge. Removing edges one by one from the end and re-checking
    # connectivity costs O(n) per try, O(n^2) in total: seconds even for n = 3000.
    n = 8000 if langs.compiled() else 3000
    edges = [[1, 2], [2, 3], [1, 3]] + [[i, i + 1] for i in range(3, n)]
    start = time.perf_counter()
    got = m.find_redundant_connection([list(e) for e in edges])
    elapsed = time.perf_counter() - start
    assert list(got) == [1, 3], f"the cycle 1-2-3 is closed by [1, 3], got {got}"
    assert elapsed < 0.5, f"took {elapsed:.2f}s for n = {n}; union-find needs ~0.005s (O(n^2)?)"
