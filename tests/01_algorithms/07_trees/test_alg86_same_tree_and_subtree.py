import random

from gymlib.loader import load_for

m = load_for(__file__)


def all_nodes(root):
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node)
        stack += [c for c in (node.left, node.right) if c is not None]
    return out


def serialise(node):
    """Pre-order tokens with '#' for every missing child, as a tuple (iterative)."""
    out, stack = [], [node]
    while stack:
        x = stack.pop()
        if x is None:
            out.append("#")
        else:
            out.append(x.val)
            stack += [x.right, x.left]  # left is popped first
    return tuple(out)


def brute_is_subtree(root, sub):
    """Reference: serialise every subtree of root and look for sub's serialisation among them."""
    if sub is None:
        return True
    return serialise(sub) in {serialise(node) for node in all_nodes(root)}


def ref_same(p, q):
    return m.to_level_list(p) == m.to_level_list(q)


def copy_tree(node):
    """A fresh copy with new node objects (iterative: goes through the level-order list)."""
    return m.from_level_list(m.to_level_list(node))


def random_tree(rng, n, values):
    """A random binary tree with n nodes: each new node fills a random free child slot."""
    if n == 0:
        return None
    root = m.TreeNode(rng.choice(values))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = m.TreeNode(rng.choice(values))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return root


def zigzag_chain(n, val=1):
    root = node = m.TreeNode(val)
    for i in range(1, n):
        child = m.TreeNode(val)
        if i % 2:
            node.left = child
        else:
            node.right = child
        node = child
    return root


def check_same(p, q, want=None):
    pv, qv = m.to_level_list(p), m.to_level_list(q)
    if want is None:
        want = ref_same(p, q)
    got = m.is_same_tree(p, q)
    assert got == want, f"is_same_tree(from_level_list({pv}), from_level_list({qv})) = {got}, expected {want}"
    assert m.to_level_list(p) == pv and m.to_level_list(q) == qv, "is_same_tree must not modify the trees"


def check_subtree(root, sub, want=None):
    rv, sv = m.to_level_list(root), m.to_level_list(sub)
    if want is None:
        want = brute_is_subtree(root, sub)
    got = m.is_subtree(root, sub)
    rs, ss = str(rv), str(sv)
    rs = rs if len(rs) <= 300 else rs[:300] + "...]"
    ss = ss if len(ss) <= 300 else ss[:300] + "...]"
    assert got == want, f"is_subtree(from_level_list({rs}), from_level_list({ss})) = {got}, expected {want}"
    assert m.to_level_list(root) == rv and m.to_level_list(sub) == sv, "is_subtree must not modify the trees"
    return want


def t(values):
    return m.from_level_list(values)


def test_examples():
    check_same(t([1, 2, 3]), t([1, 2, 3]), True)
    check_same(t([1, 2]), t([1, None, 2]), False)
    check_subtree(t([3, 4, 5, 1, 2]), t([4, 1, 2]), True)
    check_subtree(t([3, 4, 5, 1, 2, None, None, None, None, 0]), t([4, 1, 2]), False)
    check_subtree(t([1, 2]), None, True)
    check_subtree(None, t([1]), False)


def test_same_tree_empty_and_single():
    check_same(None, None, True)
    check_same(None, t([1]), False)
    check_same(t([1]), None, False)
    check_same(t([1]), t([1]), True)
    check_same(t([1]), t([2]), False)
    check_same(t([-12, 340]), t([-12, 340]), True)


def test_same_tree_needs_shape_and_values():
    check_same(t([1, 2, 1]), t([1, 1, 2]), False)  # mirrored values
    check_same(t([1, 2, 3]), t([1, 2, 3, 4]), False)  # one extra leaf
    check_same(t([1, 2, 3, None, 4]), t([1, 2, 3, 4]), False)  # same values, the 4 hangs on the other side
    check_same(t([5, 5, 5, 5, 5]), t([5, 5, 5, 5, 5]), True)


def test_same_tree_compares_values_not_nodes():
    a = t([1, 2, 3])
    check_same(a, a, True)  # the very same object
    check_same(a, copy_tree(a), True)  # equal trees made of different node objects


def test_subtree_empty_cases():
    check_subtree(None, None, True)
    check_subtree(t([1]), None, True)
    check_subtree(None, t([1]), False)


def test_subtree_must_match_down_to_the_leaves():
    check_subtree(t([3, 4, 5, 1, 2]), t([4, 1, 2, 0]), False)  # sub has an extra child
    check_subtree(t([1, 2, 3]), t([1, 2]), False)  # only the top part of root matches
    check_subtree(t([2, 1]), t([2]), False)  # the 2 in root has a child, the sub's 2 does not
    check_subtree(t([1, 2, 3, 4]), t([2, None, 4]), False)  # same values, 4 on the wrong side
    check_subtree(t([1, 1]), t([1]), True)  # the leaf matches


def test_subtree_whole_tree_and_later_candidates():
    check_subtree(t([3, 4, 5, 1, 2]), t([3, 4, 5, 1, 2]), True)  # root is a subtree of itself
    check_subtree(t([5, 4, 4, 1, None, 1, 2]), t([4, 1, 2]), True)  # the first 4 fails, the second matches
    check_subtree(t([1, None, 2, None, 3, 4, 5]), t([3, 4, 5]), True)  # deep on the right


def test_values_whose_digits_overlap():
    # A string encoding without separators would match "2" inside "12" or "-2".
    check_subtree(t([12]), t([2]), False)
    check_subtree(t([-2]), t([2]), False)
    check_subtree(t([1, 22]), t([2]), False)
    check_subtree(t([1, 2, 12]), t([2]), True)
    check_subtree(t([21, None, 1]), t([1]), True)


def test_random_same_tree_against_reference():
    rng = random.Random(1)
    n_same = 0
    for _ in range(300):
        p = random_tree(rng, rng.randint(0, 8), [0, 1])
        q = copy_tree(p) if rng.random() < 0.4 else random_tree(rng, rng.randint(0, 8), [0, 1])
        n_same += ref_same(p, q)
        check_same(p, q)
    assert n_same > 50  # sanity check of the generator itself


def mutated_copy(rng, node):
    """A copy of `node` with one small change: a value flipped, an extra leaf, or a leaf removed."""
    copy = copy_tree(node)
    nodes = all_nodes(copy)
    kind = rng.choice(["value", "add", "remove"])
    if kind == "value":
        target = rng.choice(nodes)
        target.val = 1 - target.val
    elif kind == "add":
        free = [(x, side) for x in nodes for side in ("left", "right") if getattr(x, side) is None]
        parent, side = rng.choice(free)
        setattr(parent, side, m.TreeNode(rng.choice([0, 1])))
    else:
        for x in nodes:
            for side in ("left", "right"):
                child = getattr(x, side)
                if child is not None and child.left is None and child.right is None:
                    setattr(x, side, None)
                    return copy
        target = rng.choice(nodes)  # a single node: flip its value instead
        target.val = 1 - target.val
    return copy


def test_random_subtree_against_brute_force():
    rng = random.Random(2)
    n_true = n_false = 0
    for _ in range(500):
        root = random_tree(rng, rng.randint(0, 14), [0, 1])
        r = rng.random()
        if root is not None and r < 0.35:
            sub = copy_tree(rng.choice(all_nodes(root)))  # a real subtree: True
        elif root is not None and r < 0.75:
            sub = mutated_copy(rng, rng.choice(all_nodes(root)))  # a near miss: usually False
        else:
            sub = random_tree(rng, rng.randint(0, 4), [0, 1])
        want = check_subtree(root, sub)
        n_true += want
        n_false += not want
    assert n_true > 100 and n_false > 100  # sanity check of the generator itself


def test_deep_and_large_trees():
    # A zig-zag chain of depth 450 (within the stated depth <= 500), all values equal: only the
    # shape tells the candidates apart.
    root = zigzag_chain(450)
    check_same(root, copy_tree(root), True)
    nodes = all_nodes(root)
    bottom = nodes[250]  # the chain from depth 251 down: 200 nodes
    check_subtree(root, copy_tree(bottom), True)
    changed = copy_tree(bottom)
    last = all_nodes(changed)[-1]
    last.val = 2
    check_subtree(root, changed, False)
    longer = copy_tree(bottom)
    tip = all_nodes(longer)[-1]  # the deepest node of the chain
    tip.left, tip.right = m.TreeNode(1), m.TreeNode(1)  # no node of the chain has two children
    check_subtree(root, longer, False)

    rng = random.Random(3)
    big = random_tree(rng, 2000, [0, 1, 2])
    big_subtrees = {serialise(x) for x in all_nodes(big)}
    candidates = [x for x in all_nodes(big) if 30 <= len(all_nodes(x)) <= 300]
    for _ in range(5):
        node = rng.choice(candidates)
        check_subtree(big, copy_tree(node), True)
        near_miss = mutated_copy(rng, node)
        check_subtree(big, near_miss, serialise(near_miss) in big_subtrees)
