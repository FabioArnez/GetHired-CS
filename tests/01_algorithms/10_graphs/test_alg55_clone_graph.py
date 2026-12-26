import random

from gymlib.loader import load_for

m = load_for(__file__)


def reachable(node):
    """All nodes reachable from `node`, as a list (identity-based)."""
    if node is None:
        return []
    seen, stack = {id(node): node}, [node]
    while stack:
        cur = stack.pop()
        for nb in cur.neighbors:
            if id(nb) not in seen:
                seen[id(nb)] = nb
                stack.append(nb)
    return list(seen.values())


def check(adj):
    original = m.build_graph(adj)
    orig_nodes = reachable(original)
    clone = m.clone_graph(original)
    assert clone is not None, f"clone_graph returned None for adjacency {adj}"
    assert clone is not original, "clone_graph returned the original node, not a copy"
    clone_nodes = reachable(clone)
    shared = {id(n) for n in orig_nodes} & {id(n) for n in clone_nodes}
    assert not shared, f"the copy of {adj} reuses {len(shared)} original node(s): every node must be new"
    assert all(isinstance(n, m.Node) for n in clone_nodes), "the copy must be made of Node objects"
    assert clone.val == original.val, f"the returned node should copy node {original.val}, got {clone.val}"
    got = m.to_adj_list(clone)
    assert got == adj, f"clone of {adj} has adjacency {got}"
    assert m.to_adj_list(original) == adj, f"the original graph was modified: {m.to_adj_list(original)}"


def random_connected_adj(rng, n, extra):
    edges = set()
    for v in range(2, n + 1):  # random spanning tree
        u = rng.randint(1, v - 1)
        edges.add((u, v))
    for _ in range(extra):
        u, v = rng.sample(range(1, n + 1), 2) if n >= 2 else (1, 1)
        if u != v:
            edges.add((min(u, v), max(u, v)))
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u - 1].append(v)
        adj[v - 1].append(u)
    for nbrs in adj:
        rng.shuffle(nbrs)  # neighbour order must be preserved, whatever it is
    return adj


def test_examples():
    check([[2, 4], [1, 3], [2, 4], [1, 3]])
    check([[]])
    got = m.clone_graph(None)
    assert got is None, f"clone_graph(None) should be None, got {got!r}"


def test_two_nodes_and_a_triangle():
    check([[2], [1]])
    check([[2, 3], [1, 3], [1, 2]])  # a cycle of length 3


def test_star_and_complete_graph():
    check([[2, 3, 4, 5], [1], [1], [1], [1]])
    n = 6
    check([[j for j in range(1, n + 1) if j != i] for i in range(1, n + 1)])


def test_neighbour_order_is_preserved():
    check([[4, 2, 3], [3, 1], [1, 2, 4], [3, 1]])


def test_random_graphs():
    rng = random.Random(1)
    for _ in range(150):
        n = rng.randint(1, 30)
        check(random_connected_adj(rng, n, extra=rng.randint(0, 2 * n)))


def test_largest_graph():
    rng = random.Random(2)
    check(random_connected_adj(rng, 100, extra=400))
