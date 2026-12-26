"""ltree03 · Sum of the Values at One Depth  (easy · 8 min)

Lesson: Walking a tree: depth first in three orders, and level by level (learn/09_trees)
Kind: complete the missing lines. The breadth-first loop is given.

Problem
-------
Return the sum of the values of all nodes at depth `d` of a binary tree. The root has depth 0, its children have
depth 1, and so on. If the tree has no node at that depth (or is empty), the sum is 0.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    sum_at_depth(from_level_list([6, 2, 7, 9, 4, None, 5]), 0)   ->  6
    sum_at_depth(from_level_list([6, 2, 7, 9, 4, None, 5]), 1)   ->  9      (2 + 7)
    sum_at_depth(from_level_list([6, 2, 7, 9, 4, None, 5]), 2)   ->  18     (9 + 4 + 5)
    sum_at_depth(from_level_list([6, 2, 7, 9, 4, None, 5]), 3)   ->  0      (no node is that deep)
    sum_at_depth(from_level_list([]), 0)                         ->  0

Aim for
-------
O(n) time. Use the deque as a queue: `popleft()` and `append()` are O(1).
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


def sum_at_depth(root: TreeNode | None, d: int) -> int:
    if root is None:
        return 0
    total = 0
    queue: deque[tuple[TreeNode, int]] = deque([(root, 0)])  # 1. put the root in the queue, with its depth
    while queue:  # 4. repeat until the queue is empty
        # 2. take a (node, depth) pair from the front.
        # TODO: your code here
        raise NotImplementedError
        if depth == d:  # handle the node
            total += node.val
        # 3. add the children that exist at the back, each with its own depth.
        # TODO: your code here
        raise NotImplementedError
    return total
