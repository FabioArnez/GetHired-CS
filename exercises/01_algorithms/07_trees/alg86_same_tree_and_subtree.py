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
    # TODO: your code here
    raise NotImplementedError


def is_subtree(root: TreeNode | None, sub: TreeNode | None) -> bool:
    # TODO: your code here
    raise NotImplementedError
