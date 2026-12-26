"""ltree08 · The Largest All-Even Subtree  (medium · 15 min)

Lesson: Return one thing, record another (learn/09_trees)
Kind: write it yourself.

Problem
-------
A subtree is a node together with everything below it. Return the number of nodes in the largest subtree of a
binary tree in which every value is even. If there is no such subtree, or if the tree is empty (`root` is None),
return 0.

The whole subtree has to be even: a node with an even value and an odd value somewhere below it does not
qualify, but a smaller subtree further down may.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    largest_even_subtree(from_level_list([3, 4, 6, 2, 8, None, 5]))   ->  3    (4 with 2 and 8; below the 6 is a 5)
    largest_even_subtree(from_level_list([2, 4, 6]))                  ->  3    (the whole tree)
    largest_even_subtree(from_level_list([2, 1, None, 4, 6]))         ->  1    (the leaf 4, or the leaf 6)
    largest_even_subtree(from_level_list([7, 5, 9]))                  ->  0
    largest_even_subtree(from_level_list([]))                         ->  0

Constraints
-----------
0 <= number of nodes <= 10^4, height <= 500 (so recursion is fine). Values are integers and may be zero (which is
even) or negative.

Aim for
-------
O(n) time: one walk. O(height) extra space. One test counts how many node values you read in a tree that is one
long path, and a solution that checks every subtree from scratch fails it.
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


def largest_even_subtree(root: TreeNode | None) -> int:
    # TODO: your code here
    raise NotImplementedError
