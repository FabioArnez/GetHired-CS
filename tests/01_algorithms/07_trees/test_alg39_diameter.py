import random
from collections import deque

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def random_tree(rng, n):
    """A random binary tree with n nodes: each new node fills a random free child slot."""
    if n == 0:
        return None
    root = m.TreeNode(rng.randint(-50, 50))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.randint(-50, 50))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def brute_diameter(root):
    """Reference: turn the tree into an undirected graph and BFS from every node."""
    if root is None:
        return 0
    adj, stack = {}, [root]
    while stack:
        node = stack.pop()
        adj.setdefault(id(node), [])
        for child in (node.left, node.right):
            if child is not None:
                adj[id(node)].append(id(child))
                adj.setdefault(id(child), []).append(id(node))
                stack.append(child)
    best = 0
    for src in adj:
        dist, queue = {src: 0}, deque([src])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        best = max(best, max(dist.values()))
    return best


def check(values, want):
    got = m.diameter(m.from_level_list(values))
    assert got == want, f"diameter(from_level_list({values})) = {got}, expected {want}"


def test_examples():
    check([1, 2, 3, 4, 5], 3)
    check([1, 2], 1)
    check([], 0)


def test_single_node():
    check([5], 0)


def test_longest_path_avoids_the_root():
    # The root has only a left subtree; the longest path is 7-5-3-2-4-6-8 (6 edges),
    # while the longest path through the root has only 4 edges.
    check([1, 2, None, 3, 4, 5, None, None, 6, 7, None, None, 8], 6)


def test_chain():
    root = node = m.TreeNode(0)
    for i in range(1, 200):
        node.right = m.TreeNode(i)
        node = node.right
    got = m.diameter(root)
    assert got == 199, f"a chain of 200 nodes has diameter 199 edges, got {got}"


def test_deep_tree_in_one_pass():
    # A chain of 480 nodes above a complete tree of 13 levels. One pass visits 8671 nodes; computing a height from
    # scratch at every node of the chain visits about 4 million.
    root = m.from_level_list(list(range(2**13 - 1)))
    for i in range(480):
        root = m.TreeNode(i, root)
    for _ in range(20 if langs.compiled() else 1):
        got = m.diameter(root)
        assert got == 492, f"a chain of 480 nodes above a complete tree of 13 levels has diameter 492, got {got}"


def test_random_against_brute_force():
    rng = random.Random(1)
    for _ in range(200):
        root = random_tree(rng, rng.randint(0, 35))
        values = m.to_level_list(root)
        got, want = m.diameter(root), brute_diameter(root)
        assert got == want, f"diameter(from_level_list({values})) = {got}, expected {want}"
