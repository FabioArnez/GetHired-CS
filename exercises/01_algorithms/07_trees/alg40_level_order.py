"""alg40 · Level-Order Traversal  (medium · 20 min)

Pattern: BFS by level with a deque                              Similar: LeetCode 102
Why it matters: "BFS, one level at a time" is the template behind right-side views,
zig-zag orders, shortest paths in unweighted graphs and multi-source flood fills. The
one idea to own is `for _ in range(len(queue))`: it processes exactly one level.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `level_order(root: TreeNode | None) -> list[list[int]]`: the node values grouped
by depth, top level first, each level listed from left to right. An empty tree gives [].

Examples
--------
    level_order(from_level_list([3, 9, 20, None, None, 15, 7]))  ->  [[3], [9, 20], [15, 7]]
    level_order(from_level_list([1, 2, None, 3]))                ->  [[1], [2], [3]]
    level_order(from_level_list([]))                             ->  []

Constraints
-----------
0 <= number of nodes <= 10^4.

Aim for
-------
O(n) time, O(w) extra space where w is the widest level. Use collections.deque:
list.pop(0) is O(n) per call.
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


def level_order(root: TreeNode | None) -> list[list[int]]:
    # TODO: your code here
    raise NotImplementedError
