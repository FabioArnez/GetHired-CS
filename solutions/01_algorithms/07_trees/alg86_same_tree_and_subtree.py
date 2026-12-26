"""alg86 · Same Tree and Subtree of Another Tree  (easy · 20 min)

Pattern: recursive DFS comparing two trees in lockstep, tried at every node     Similar: LeetCode 100, 572
Why it matters: "walk two structures in lockstep" is the core of tree equality, symmetry checks,
diffing and unification, and calling one recursive function from inside another is a step up
from single-tree recursion. The follow-up (do it in linear time) leads to serialisation and
hashing of trees - the idea behind Merkle trees and deduplicating repeated sub-expressions.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement two functions:
  * `is_same_tree(p: TreeNode | None, q: TreeNode | None) -> bool` returns True when the two
    trees have exactly the same shape and equal values at every position (two empty trees are
    the same; the nodes themselves are different objects, so compare values, not identity).
  * `is_subtree(root: TreeNode | None, sub: TreeNode | None) -> bool` returns True when some
    node of `root` is the top of a subtree that is the same tree as `sub` - the WHOLE subtree,
    down to its leaves, not just a matching top part. `root` counts as a subtree of itself.
    An empty `sub` is a subtree of every tree; a non-empty `sub` is never a subtree of an
    empty `root`.
Neither function may modify the trees.

Examples
--------
    is_same_tree(from_level_list([1, 2, 3]), from_level_list([1, 2, 3]))      ->  True
    is_same_tree(from_level_list([1, 2]), from_level_list([1, None, 2]))      ->  False  (shape)
    is_subtree(from_level_list([3, 4, 5, 1, 2]), from_level_list([4, 1, 2]))  ->  True
    is_subtree(from_level_list([3, 4, 5, 1, 2, None, None, None, None, 0]),
               from_level_list([4, 1, 2]))                                    ->  False  (the 2 has a child 0)
    is_subtree(from_level_list([1, 2]), None)                                 ->  True
    is_subtree(None, from_level_list([1]))                                    ->  False

Constraints
-----------
0 <= nodes in root <= 2000, 0 <= nodes in sub <= 1000, depth of each tree <= 500.
Values are arbitrary ints (negative, multi-digit) and may repeat.

Aim for
-------
is_same_tree: O(min(n, m)) time. is_subtree: O(n * m) with the direct approach is the expected
answer; then explain (or write) the O(n + m) idea from the Notes.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "is_same_tree: when are two EMPTY trees the same? When is exactly one of them empty? Otherwise "
    "what must hold at the two roots, and what about their children?",
    "same(p, q): both None -> True; one None -> False; else p.val == q.val and same(p.left, q.left) and "
    "same(p.right, q.right). For is_subtree, the matching subtree can start at ANY node of root.",
    "is_subtree(root, sub): if sub is None -> True; if root is None -> False; return same(root, sub) or "
    "is_subtree(root.left, sub) or is_subtree(root.right, sub).",
]
# <<< HIDE


# ----------------------------------------------------------------------------- given (do not edit)


@dataclass(eq=False)  # eq=False: nodes compare and hash by identity, like LeetCode's TreeNode
class TreeNode:
    val: int
    left: TreeNode | None = None
    right: TreeNode | None = None


def from_level_list(values: list[int | None]) -> TreeNode | None:
    """Build a tree from a LeetCode-style level-order list, None marking a missing child.

    [1, 2, 3, None, 4] is 1 with children 2 and 3, and 4 as the right child of 2.
    """
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def to_level_list(root: TreeNode | None) -> list[int | None]:
    """Inverse of from_level_list: level-order values, None for missing children, trailing Nones trimmed."""
    out: list[int | None] = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


# ----------------------------------------------------------------------------- your code


def is_same_tree(p: TreeNode | None, q: TreeNode | None) -> bool:
    # >>> SOLUTION
    if p is None or q is None:
        return p is q  # True only when BOTH are None: an empty tree equals only an empty tree
    # Same value here, and the same left and right subtrees. `and` short-circuits, so the walk
    # stops at the first difference.
    return p.val == q.val and is_same_tree(p.left, q.left) and is_same_tree(p.right, q.right)
    # <<< SOLUTION


def is_subtree(root: TreeNode | None, sub: TreeNode | None) -> bool:
    # >>> SOLUTION
    if sub is None:
        return True  # the empty tree hangs below every leaf
    if root is None:
        return False  # nothing left to match a non-empty sub against
    # Either the match starts right here, or it lies entirely inside one of the two children.
    return is_same_tree(root, sub) or is_subtree(root.left, sub) or is_subtree(root.right, sub)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: is_same_tree is O(min(n, m)) time and O(min(h_p, h_q)) stack. is_subtree runs
#   is_same_tree from each of the n nodes of root, each call costing up to O(m): O(n * m) worst
#   case (e.g. both trees full of the same value, differing only at a deep leaf), usually much
#   less because the comparison stops at the first difference. Stack: O(h_root) - the comparison
#   can never go deeper than root's own bottom.
#
# Pitfalls:
#   * Comparing only the values in one traversal order: [1, 2] and [1, None, 2] have the same
#     pre-order (and level-order) values but different shapes. Shape lives in the None children.
#   * Matching only the top of sub ("sub-structure"): sub must match a whole subtree down to the
#     leaves, so [4, 1, 2] is not a subtree when the 2 in root has an extra child.
#   * is_subtree(root.left, sub) or is_subtree(root.right, sub) must use is_subtree, not
#     is_same_tree - the match may start further down.
#   * Comparing nodes with `is` (identity) instead of `.val`: the trees are separate objects.
#
# O(n + m) via serialisation:
#   Encode each tree in pre-order WITH null markers, e.g. [4, 1, 2] -> ",4,1,#,#,2,#,#". Every
#   subtree of root appears as a contiguous block of root's encoding, so sub is a subtree exactly
#   when its encoding is a substring of root's. Two details make that "exactly":
#     * Null markers: without them, shapes collapse (see the first pitfall).
#     * A delimiter BEFORE every value: without it, root [12] -> "12##" contains sub [2] -> "2##",
#       a false match (and "-2" contains "2"). With ",12,#,#" vs ",2,#,#" the leading comma forces
#       the match to start at a token boundary.
#   Then use a linear-time string search: KMP or the Z-algorithm, both O(n + m). Python's `in` is
#   fast in practice (CPython 3.10+ switches to the linear two-way algorithm for long patterns), but
#   name KMP if asked for a bound you can explain. Rolling hashes (Rabin-Karp) give expected O(n + m).
#
# O(n + m) via Merkle-style hashing (the more "engineering" answer):
#   Post-order, give each subtree a signature built from (val, signature(left), signature(right)).
#   Either intern the triples in a dict that assigns small integer ids (exact, no collisions:
#   two subtrees get the same id iff they are the same tree), or hash them (fast, but compare
#   for real on a hash match). Compute sub's id, then check whether any node of root has it.
#   The same idea finds all duplicate subtrees (LeetCode 652) and is how Merkle trees let Git and
#   content-addressed stores spot identical directories without comparing every file.
#
# Follow-ups interviewers ask:
#   * Is a tree symmetric (LeetCode 101, also in alg38's Notes)?  The same lockstep walk, but
#     mirrored: mirror(a, b) = a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left).
#   * Iterative is_same_tree?  One stack of (p, q) pairs; pop, apply the same three checks, push
#     (p.left, q.left) and (p.right, q.right).
#   * Sub-structure instead of subtree (sub only has to match a top part)?  In the comparison, a
#     missing node in sub matches anything: `if q is None: return True`.
# Related: alg37 (single-tree recursion), alg38 (mirror), alg46 (serialisation with null markers).
# <<< HIDE
