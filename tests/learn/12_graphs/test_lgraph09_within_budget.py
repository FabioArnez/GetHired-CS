import random

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

ROADS = {"P": [("Q", 2), ("R", 7)], "Q": [("R", 3), ("U", 8)], "R": [("U", 1)], "U": []}


def cheapest_costs(roads, start):
    """Reference without a heap: relax every edge again and again until no cost improves."""
    best = {node: float("inf") for node in roads}
    best[start] = 0
    changed = True
    while changed:
        changed = False
        for node in roads:
            for nb, w in roads[node]:
                if best[node] + w < best[nb]:
                    best[nb] = best[node] + w
                    changed = True
    return best


def check(roads, start, budget):
    copy = {node: list(edges) for node, edges in roads.items()}
    got = m.within_budget(copy, start, budget)
    best = cheapest_costs(roads, start)
    want = sorted(node for node in roads if best[node] <= budget)
    assert got == want, f"within_budget({roads}, {start!r}, {budget}) returned {got!r}, expected {want!r}"


class Counting(dict):
    """A dict that counts how often the roads of a node are asked for."""

    looked = 0

    def __getitem__(self, key):
        self.looked += 1
        return super().__getitem__(key)


def test_examples():
    check(ROADS, "P", 5)
    check(ROADS, "P", 6)
    check(ROADS, "P", 1)
    check(ROADS, "R", 10)


def test_exactly_on_the_budget_counts():
    check(ROADS, "P", 2)
    check(ROADS, "P", 4)
    check({"A": [("B", 3)], "B": []}, "A", 3)


def test_a_cheaper_way_round_is_found():
    roads = {"S": [("A", 9), ("B", 1)], "A": [], "B": [("C", 1)], "C": [("A", 1)]}
    check(roads, "S", 3)
    check(roads, "S", 2)
    check(roads, "S", 8)


def test_budget_zero_and_roads_that_cost_nothing():
    check(ROADS, "P", 0)
    check({"A": [("B", 0)], "B": [("C", 0)], "C": [("D", 4)], "D": []}, "A", 0)
    check({"A": [("B", 0)], "B": [("A", 0)]}, "B", 0)


def test_a_negative_budget_reaches_nothing():
    check(ROADS, "P", -1)
    check({"A": []}, "A", -5)


def test_nodes_that_cannot_be_reached():
    roads = {"A": [("B", 1)], "B": [], "C": [("A", 1)], "D": [("D", 0)]}
    check(roads, "A", 100)
    check(roads, "C", 100)
    check(roads, "D", 100)


def test_roads_listed_twice_and_roads_in_both_directions():
    roads = {"A": [("B", 5), ("B", 2), ("C", 4)], "B": [("A", 2), ("C", 1)], "C": [("B", 1)]}
    check(roads, "A", 2)
    check(roads, "A", 3)
    check(roads, "C", 3)


def test_random_graphs_against_repeated_relaxation():
    rng = random.Random(21)
    for _ in range(300):
        nodes = list("ABCDEFG"[: rng.randint(1, 7)])
        roads = {node: [] for node in nodes}
        for _ in range(rng.randint(0, 14)):
            roads[rng.choice(nodes)].append((rng.choice(nodes), rng.randint(0, 6)))
        check(roads, rng.choice(nodes), rng.randint(0, 12))


@pytest.mark.not_for("cpp", "rust", reason="the dict that counts arrives as a plain map; the next test measures instead")
def test_stops_at_the_first_node_over_the_budget():
    n = 3000
    names = [f"n{k:04d}" for k in range(n)]
    roads = Counting({names[k]: [(names[k + 1], 1)] for k in range(n - 1)})
    roads[names[-1]] = []
    got = m.within_budget(roads, names[0], 5)
    assert got == names[:6], f"a chain of {n} nodes with roads of cost 1 and a budget of 5: expected the first 6 nodes, got {got!r}"
    assert roads.looked <= 10, (
        f"the search looked at the roads of {roads.looked} nodes of the chain; with a budget of 5 it should stop "
        "at the first node that costs more than the budget"
    )


def test_the_roads_of_a_node_over_the_budget_cost_nothing():
    # A chain of cost 1 to n7. With a budget of 5, n6 is the first node that is too expensive, and very many roads
    # leave it, each cheaper than the one before. A search that relaxes them puts every one of them on the heap.
    many = 600_000 if langs.compiled() else 2000
    roads = {f"n{k}": [(f"n{k + 1}", 1)] for k in range(6)}
    roads["n6"] = [("n7", cost) for cost in range(many, 0, -1)]
    roads["n7"] = []
    for budget, reached in ((0, 1), (3, 4), (5, 6)):
        got = m.within_budget(roads, "n0", budget)
        want = [f"n{k}" for k in range(reached)]
        assert got == want, f"a chain of roads of cost 1 and a budget of {budget}: expected {want}, got {got!r}"


def test_large_graph():
    side = 120  # a grid of one-way roads: right costs 1, down costs 2
    name = lambda r, c: f"{r:03d}-{c:03d}"  # noqa: E731
    roads = {}
    for r in range(side):
        for c in range(side):
            edges = []
            if c + 1 < side:
                edges.append((name(r, c + 1), 1))
            if r + 1 < side:
                edges.append((name(r + 1, c), 2))
            roads[name(r, c)] = edges
    budget = 150
    got = m.within_budget(roads, name(0, 0), budget)
    want = sorted(name(r, c) for r in range(side) for c in range(side) if c + 2 * r <= budget)
    assert got == want, f"a grid of {side * side} nodes with a budget of {budget}: expected {len(want)} nodes, got {len(got)}"
