"""ltree04 · The Deepest Node, Leftmost First  (easy · 15 min)

Lesson: Walking a tree: depth first in three orders, and level by level (learn/09_trees)
Kind: write it yourself.

Problem
-------
Return the value of the leftmost node on the lowest level of a binary tree: among the nodes with the greatest
depth, the one that comes first when that level is read from left to right. The tree is not empty.

"Leftmost" is about the place on the level, not about being a left child: in the second example the answer is a
right child.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    deepest_leftmost(from_level_list([6, 2, 7, 9, 4, None, 5]))            ->  9
    deepest_leftmost(from_level_list([1, 2, 3, None, 4, 5]))               ->  4    (depth 2 holds 4 and 5)
    deepest_leftmost(from_level_list([1, 2, 3, None, None, 5, 6, 7]))      ->  7    (the lowest level is 7 alone)
    deepest_leftmost(from_level_list([8]))                                 ->  8

Constraints
-----------
1 <= number of nodes <= 10^5, height <= 500. Values may repeat.

Aim for
-------
O(n) time, one walk. With a queue, use `collections.deque`: `list.pop(0)` is O(n) per call.

Similar: LeetCode 513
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
    """Build a tree from a level-order list, None marking a missing child.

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


def deepest_leftmost(root: TreeNode) -> int:
    # TODO: your code here
    raise NotImplementedError
