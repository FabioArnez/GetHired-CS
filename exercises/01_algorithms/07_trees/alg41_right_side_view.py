"""alg41 · Right Side View  (medium · 20 min)

Pattern: BFS by level (keep the last node) or DFS right-first   Similar: LeetCode 199
Why it matters: a small twist on level-order traversal that punishes the tempting
shortcut (walking down the right spine). Interviewers use it to see whether you test your
idea on a counterexample before coding it.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `right_side_view(root: TreeNode | None) -> list[int]`: the values you would see
standing to the right of the tree, from top to bottom. That is, for every depth, the value
of the right-most node at that depth. An empty tree gives [].

Examples
--------
    right_side_view(from_level_list([1, 2, 3, None, 5, None, 4]))  ->  [1, 3, 4]
    right_side_view(from_level_list([1, 2, 3, 4]))                 ->  [1, 3, 4]
    right_side_view(from_level_list([]))                           ->  []

In the second example, 4 is a left-side node, but nothing at its depth is further right.

Constraints
-----------
0 <= number of nodes <= 10^4.

Aim for
-------
O(n) time, O(w) extra space (BFS) or O(h) (DFS).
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


def right_side_view(root: TreeNode | None) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
