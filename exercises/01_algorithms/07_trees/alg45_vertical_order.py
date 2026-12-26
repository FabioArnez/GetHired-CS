"""alg45 · Vertical Order Traversal  (medium · 30 min)

Pattern: traversal with coordinates, then sort by a key tuple   Similar: LeetCode 987 (and 314)
Why it matters: tests whether you pin down an ordering precisely before coding, and
whether you reach for "collect (key, value) pairs, sort once" instead of juggling several
nested structures. Tuple sort keys are the Python idiom for multi-level tie-breaking.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Give every node a (row, column) position: the root is at (0, 0); the left child of a node
at (r, c) is at (r + 1, c - 1) and its right child at (r + 1, c + 1).

Implement `vertical_order(root: TreeNode | None) -> list[list[int]]`: one list per column,
from the left-most column to the right-most. Inside a column, order the values
  1. by row, top to bottom, then
  2. for nodes sharing the same row AND column, by value, smallest first.
An empty tree gives [].

Examples
--------
    vertical_order(from_level_list([3, 9, 20, None, None, 15, 7]))  ->  [[9], [3, 15], [20], [7]]
    vertical_order(from_level_list([1, 2, 3, 4, 5, 6, 7]))          ->  [[4], [2], [1, 5, 6], [3], [7]]
    vertical_order(from_level_list([1, 2, 3, 4, 6, 5, 7]))          ->  [[4], [2], [1, 5, 6], [3], [7]]

In the last two examples, 5 and 6 share position (2, 0), so they are sorted by value.

Constraints
-----------
0 <= number of nodes <= 10^4; values may repeat.

Aim for
-------
O(n log n) time (one sort), O(n) extra space.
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


def vertical_order(root: TreeNode | None) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
