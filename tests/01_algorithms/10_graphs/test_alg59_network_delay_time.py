import random
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def bellman_ford(times, n, k):
    """Reference: relax every edge until nothing changes (at most n - 1 rounds)."""
    INF = float("inf")
    dist = [INF] * (n + 1)
    dist[k] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in times:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    worst = max(dist[1:])
    return -1 if worst == INF else worst


def short(x, limit=200):
    s = repr(x)
    return s if len(s) <= limit else s[:limit] + "..."


def check(times, n, k, want=None):
    if want is None:
        want = bellman_ford(times, n, k)
    got = m.network_delay_time([list(e) for e in times], n, k)
    assert got == want, f"network_delay_time({short(times)}, n={n}, k={k}) = {got}, expected {want}"


def random_graph(rng, n, n_edges, max_w=20):
    return [[rng.randint(1, n), rng.randint(1, n), rng.randint(0, max_w)] for _ in range(n_edges)]


def test_examples():
    check([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2, 2)
    check([[1, 2, 1]], 2, 1, 1)
    check([[1, 2, 1]], 2, 2, -1)
    check([], 1, 1, 0)


def test_longer_path_can_be_faster():
    # 1 -> 3 directly costs 10; 1 -> 2 -> 3 costs 2. The last node is reached at time 2.
    check([[1, 3, 10], [1, 2, 1], [2, 3, 1]], 3, 1, 2)


def test_zero_weights_parallel_edges_self_loops():
    check([[1, 2, 0], [2, 3, 0]], 3, 1, 0)
    check([[1, 2, 7], [1, 2, 3], [1, 2, 5]], 2, 1, 3)
    check([[1, 1, 4], [1, 2, 2], [2, 2, 0]], 2, 1, 2)


def test_unreachable_node():
    check([[1, 2, 1], [2, 3, 1]], 4, 1, -1)


def test_random_against_bellman_ford():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 12)
        times = random_graph(rng, n, rng.randint(0, 4 * n))
        check(times, n, rng.randint(1, n))


def test_large_graph_is_fast():
    rng = random.Random(2)
    n, n_edges = 5000, 50_000
    times = [[i, i + 1, rng.randint(500, 1000)] for i in range(1, n)]  # a slow chain reaches everyone
    times += random_graph(rng, n, n_edges - len(times), max_w=1000)
    want = bellman_ford(times, n, 1)
    start = time.perf_counter()
    got = m.network_delay_time([list(e) for e in times], n, 1)
    elapsed = time.perf_counter() - start
    assert got == want, f"wrong answer on the large graph: got {got}, expected {want}"
    assert elapsed < 1.0, f"took {elapsed:.2f}s for 5000 nodes / 50_000 edges; Dijkstra with heapq needs ~0.05s"
    if langs.compiled():
        # Only the chain leads forward, and its edges come last to first: Bellman-Ford needs a round for every node.
        times = [[i, i + 1, rng.randint(1, 1000)] for i in range(n - 1, 0, -1)]
        want = sum(w for _, _, w in times)
        times += [[max(u, v), min(u, v), w] for u, v, w in random_graph(rng, n, n_edges - len(times), max_w=1000)]
        check(times, n, 1, want)
