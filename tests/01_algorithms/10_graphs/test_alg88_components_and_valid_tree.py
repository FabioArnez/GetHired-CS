import random
import time
from collections import deque

from gymlib.loader import load_for

m = load_for(__file__)


def bfs_components(n, edges):
    """Reference: BFS from every unseen node; one start = one component."""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen, count = [False] * n, 0
    for s in range(n):
        if seen[s]:
            continue
        count += 1
        seen[s] = True
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    queue.append(v)
    return count


def brute_is_tree(n, edges):
    """Reference without the n - 1 edges shortcut: connected, and EVERY edge is a bridge
    (removing it splits the graph), i.e. no edge lies on a cycle."""
    base = bfs_components(n, edges)
    if base != 1:
        return False
    return all(bfs_components(n, edges[:i] + edges[i + 1 :]) == 2 for i in range(len(edges)))


def short(x, limit=200):
    s = repr(x)
    return s if len(s) <= limit else s[:limit] + "..."


def check(n, edges, components=None, tree=None):
    if components is None:
        components = bfs_components(n, edges)
    if tree is None:
        tree = brute_is_tree(n, edges)
    got = m.count_components(n, [list(e) for e in edges])
    assert got == components, f"count_components({n}, {short(edges)}) = {got}, expected {components}"
    got = m.valid_tree(n, [list(e) for e in edges])
    assert got == tree, f"valid_tree({n}, {short(edges)}) = {got}, expected {tree}"


def random_tree_edges(rng, n):
    """A random labelled tree: node i > 0 attaches to a random earlier node; shuffled labels,
    order and orientation."""
    label = list(range(n))
    rng.shuffle(label)
    edges = [[label[rng.randrange(i)], label[i]] for i in range(1, n)]
    rng.shuffle(edges)
    return [e if rng.random() < 0.5 else e[::-1] for e in edges]


def test_examples():
    assert m.count_components(6, [[0, 1], [2, 3], [3, 4]]) == 3
    assert m.count_components(3, []) == 3
    assert m.valid_tree(5, [[0, 1], [1, 2], [1, 3], [3, 4]]) is True
    assert m.valid_tree(5, [[0, 1], [1, 2], [2, 0], [3, 4]]) is False
    assert m.valid_tree(4, [[0, 1], [2, 3]]) is False
    assert m.valid_tree(1, []) is True


def test_single_node_and_single_edge():
    check(1, [], 1, True)
    check(2, [[1, 0]], 1, True)
    check(2, [], 2, False)


def test_isolated_nodes():
    check(4, [], 4, False)
    check(5, [[0, 4]], 4, False)
    check(4, [[0, 1], [1, 2]], 2, False)  # node 3 is isolated: connected parts are not enough


def test_forests_are_not_trees():
    check(6, [[0, 1], [1, 2], [3, 4]], 3, False)
    check(7, [[0, 1], [0, 2], [3, 4], [3, 5], [3, 6]], 2, False)


def test_cycles():
    check(3, [[0, 1], [1, 2], [2, 0]], 1, False)  # connected, but 3 edges on 3 nodes
    check(5, [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0]], 1, False)
    check(4, [[0, 1], [1, 2], [2, 3], [3, 1]], 1, False)


def test_n_minus_one_edges_is_not_enough():
    # Exactly n - 1 edges, yet a cycle on one side and a separate piece on the other.
    check(5, [[0, 1], [1, 2], [2, 0], [3, 4]], 2, False)
    check(6, [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5]], 2, False)


def test_stars_paths_and_orientation():
    check(5, [[0, 1], [0, 2], [0, 3], [0, 4]], 1, True)
    check(5, [[1, 0], [2, 0], [3, 0], [4, 0]], 1, True)
    check(5, [[3, 4], [0, 1], [2, 3], [1, 2]], 1, True)  # a path, edges out of order


def test_random_graphs_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 10)
        pairs = [[u, v] for u in range(n) for v in range(u + 1, n)]
        edges = rng.sample(pairs, rng.randint(0, min(len(pairs), n + 2)))
        edges = [e if rng.random() < 0.5 else e[::-1] for e in edges]
        check(n, edges)


def test_random_trees_and_near_trees():
    rng = random.Random(2)
    for _ in range(200):
        n = rng.randint(1, 12)
        edges = random_tree_edges(rng, n)
        check(n, edges, 1, True)
        if n >= 2:  # drop one edge: a forest of two trees
            i = rng.randrange(len(edges))
            check(n, edges[:i] + edges[i + 1 :], 2, False)
        present = {frozenset(e) for e in edges}
        missing = [[u, v] for u in range(n) for v in range(u + 1, n) if frozenset((u, v)) not in present]
        if missing:  # add one edge: still connected, but now with a cycle
            check(n, edges + [rng.choice(missing)], 1, False)
        if missing and n >= 3:  # move one edge: n - 1 edges, a cycle, and a cut-off piece (usually)
            i = rng.randrange(len(edges))
            check(n, edges[:i] + edges[i + 1 :] + [rng.choice(missing)])


def test_large_path_and_star_are_fast():
    # A recursive DFS on a 10^5-node path, or a recursive find() on a long union-find chain,
    # goes ~10^5 calls deep and raises RecursionError.
    n = 100_000
    path = [[i, i + 1] for i in range(n - 1)]
    reverse_path = [[i + 1, i] for i in range(n - 1)]
    star = [[0, i] for i in range(1, n)]
    start = time.perf_counter()
    for name, edges in (("path", path), ("reversed path", reverse_path), ("star", star)):
        got = m.count_components(n, [list(e) for e in edges])
        assert got == 1, f"count_components on a {name} of {n} nodes = {got}, expected 1"
        got = m.valid_tree(n, [list(e) for e in edges])
        assert got is True, f"valid_tree on a {name} of {n} nodes = {got}, expected True"
    split = path[: n // 2 - 1] + path[n // 2 :]  # remove the middle edge
    got = m.count_components(n, [list(e) for e in split])
    assert got == 2, f"count_components on a path of {n} nodes without its middle edge = {got}, expected 2"
    got = m.valid_tree(n, [list(e) for e in split])
    assert got is False, f"valid_tree on a path of {n} nodes without its middle edge = {got}, expected False"
    closed = path + [[n - 1, 0]]
    got = m.count_components(n, [list(e) for e in closed])
    assert got == 1, f"count_components on a cycle through all {n} nodes = {got}, expected 1"
    got = m.valid_tree(n, [list(e) for e in closed])
    assert got is False, f"valid_tree on a cycle through all {n} nodes = {got}, expected False"
    elapsed = time.perf_counter() - start
    assert elapsed < 1.5, f"too slow: took {elapsed:.2f}s for graphs with {n} nodes; near-linear needs ~0.3s"
