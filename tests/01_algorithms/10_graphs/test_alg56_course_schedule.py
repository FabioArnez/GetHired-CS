import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute_has_cycle(n, prereqs):
    """Reference: transitive closure (Floyd-Warshall on booleans); a cycle = a node reaching itself."""
    reach = [[False] * n for _ in range(n)]
    for a, b in prereqs:
        reach[b][a] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                row_k, row_i = reach[k], reach[i]
                for j in range(n):
                    if row_k[j]:
                        row_i[j] = True
    return any(reach[i][i] for i in range(n))


def short(x, limit=200):
    s = repr(x)
    return s if len(s) <= limit else s[:limit] + "..."


def check_order(n, prereqs, order):
    """A valid answer is a permutation of 0..n-1 that puts every b before its a."""
    assert sorted(order) == list(range(n)), (
        f"find_order({n}, {short(prereqs)}) = {short(order)} is not a permutation of 0..{n - 1}"
    )
    pos = {c: i for i, c in enumerate(order)}
    for a, b in prereqs:
        assert pos[b] < pos[a], (
            f"find_order({n}, {short(prereqs)}) = {short(order)} takes course {a} before its prerequisite {b}"
        )


def check(n, prereqs, feasible=None):
    if feasible is None:
        feasible = not brute_has_cycle(n, prereqs)
    got = m.can_finish(n, [list(p) for p in prereqs])
    assert got == feasible, f"can_finish({n}, {short(prereqs)}) = {got}, expected {feasible}"
    order = m.find_order(n, [list(p) for p in prereqs])
    if feasible:
        check_order(n, prereqs, list(order))
    else:
        assert list(order) == [], f"find_order({n}, {short(prereqs)}) = {short(order)}, expected [] (there is a cycle)"


def test_examples():
    assert m.can_finish(2, [[1, 0]]) is True
    assert m.can_finish(2, [[1, 0], [0, 1]]) is False
    check_order(4, [[1, 0], [2, 0], [3, 1], [3, 2]], m.find_order(4, [[1, 0], [2, 0], [3, 1], [3, 2]]))
    assert m.find_order(2, [[1, 0], [0, 1]]) == []
    assert m.find_order(1, []) == [0]


def test_no_prerequisites():
    check(3, [], True)
    check(1, [], True)


def test_edge_direction():
    # [1, 0] means 0 before 1: the only valid order is [0, 1].
    got = m.find_order(2, [[1, 0]])
    assert list(got) == [0, 1], f"find_order(2, [[1, 0]]) = {got}, expected [0, 1] (0 is the prerequisite)"


def test_diamond_is_not_a_cycle():
    # 0 -> 1 -> 3 and 0 -> 2 -> 3: course 3 is reached twice, but there is no cycle.
    check(4, [[1, 0], [2, 0], [3, 1], [3, 2]], True)


def test_self_loop_and_longer_cycles():
    check(1, [[0, 0]], False)
    check(3, [[1, 0], [2, 1], [0, 2]], False)
    check(5, [[1, 0], [2, 1], [3, 2], [1, 3], [4, 0]], False)  # cycle 1 -> 2 -> 3 -> 1 not at the start


def test_repeated_pairs_and_disconnected_parts():
    check(4, [[1, 0], [1, 0], [3, 2]], True)
    check(6, [[1, 0], [2, 1], [4, 3], [3, 4]], False)  # one part fine, the other has a cycle


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 10)
        prereqs = []
        for _ in range(rng.randint(0, 2 * n)):
            a, b = rng.randrange(n), rng.randrange(n)
            if rng.random() < 0.8:  # mostly "forward" edges so many graphs are acyclic
                a, b = max(a, b), min(a, b)
            if a != b or rng.random() < 0.05:
                prereqs.append([a, b])
        check(n, prereqs)


def test_random_dags_with_relabelled_courses():
    rng = random.Random(2)
    for _ in range(100):
        n = rng.randint(2, 40)
        label = list(range(n))
        rng.shuffle(label)  # hide the topological order behind random labels
        prereqs = []
        for _ in range(rng.randint(0, 3 * n)):
            i, j = sorted(rng.sample(range(n), 2))
            prereqs.append([label[j], label[i]])
        check(n, prereqs, True)


def test_long_chain():
    n = 400
    prereqs = [[i + 1, i] for i in range(n - 1)]
    check(n, prereqs, True)
    check(n, prereqs + [[0, n - 1]], False)


def test_large_layered_graph_is_fast():
    # 10 layers x 1000 courses, each course needs 5 courses of the previous layer: 45_000 pairs.
    rng = random.Random(3)
    layers, width = 10, 1000
    n = layers * width
    prereqs = []
    for layer in range(1, layers):
        for k in range(width):
            a = layer * width + k
            for b in rng.sample(range((layer - 1) * width, layer * width), 5):
                prereqs.append([a, b])
    start = time.perf_counter()
    ok = m.can_finish(n, prereqs)
    order = m.find_order(n, prereqs)
    elapsed = time.perf_counter() - start
    assert ok is True, "can_finish on a large DAG returned False"
    check_order(n, prereqs, list(order))
    assert elapsed < 1.0, f"too slow: took {elapsed:.2f}s for 10_000 courses and 45_000 pairs; O(V + E) needs ~0.05s"
    # A cycle through all layers: 0 -> 1000 -> 2000 -> ... -> 9000 -> 0.
    chain = [[layer * width, (layer - 1) * width] for layer in range(1, layers)]
    cyclic = prereqs + chain + [[0, (layers - 1) * width]]
    assert m.can_finish(n, cyclic) is False, "can_finish missed a cycle through all 10 layers"
    assert m.find_order(n, cyclic) == [], "find_order should return [] when there is a cycle"
