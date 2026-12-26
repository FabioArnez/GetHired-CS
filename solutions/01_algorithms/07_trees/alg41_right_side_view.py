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

# >>> HIDE
HINTS = [
    "Is the answer simply the right spine (root, root.right, root.right.right, ...)? Try the "
    "tree [1, 2, 3, 4].",
    "You need one value per depth: the last node of each level in a level-order traversal.",
    "BFS by level: for i in range(len(queue)), pop; when i == size - 1, record the value. "
    "(Or DFS visiting right before left, recording a node when its depth == len(result).)",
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


def right_side_view(root: TreeNode | None) -> list[int]:
    # >>> SOLUTION
    if root is None:
        return []
    view: list[int] = []
    queue = deque([root])
    while queue:
        size = len(queue)  # the queue holds exactly one level here
        for i in range(size):
            node = queue.popleft()
            if i == size - 1:  # last node of the level = the one seen from the right
                view.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
    return view
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(w) space for the queue (w = widest level).
#
# The trap: following root.right only. It fails whenever the right spine is shorter than the
# tree ([1, 2, 3, 4] -> the 4 on the left side is visible). State a counterexample out loud
# before committing to an idea: interviewers notice.
#
# DFS alternative, O(h) space: visit right before left and record the first node seen at
# each depth.
#     def dfs(node, depth):
#         if node is None: return
#         if depth == len(view): view.append(node.val)     # first visit at this depth
#         dfs(node.right, depth + 1); dfs(node.left, depth + 1)
#
# Follow-ups interviewers like:
#   * Left side view? Record i == 0 instead (or DFS left-first).
#   * Boundary of a binary tree (LeetCode 545): left boundary + leaves + reversed right boundary.
#   * Bottom view / top view: needs column indices; see alg45 (vertical order).
# Related: alg40 (the BFS-by-level template), alg45 (columns instead of levels).
# <<< HIDE
