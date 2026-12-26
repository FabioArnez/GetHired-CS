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

# >>> HIDE
HINTS = [
    "Which walk hands you the nodes level by level, each level from left to right? In that order, where does the "
    "answer stand among the nodes of its own level?",
    "Breadth first with `(node, depth)` pairs in the queue. The first node that comes out with a depth greater "
    "than every depth seen so far is the leftmost node of a new level.",
    "Keep `best_val` and `best_depth`, starting with the root and 0. When a pair comes out with "
    "`depth > best_depth`, store its value and its depth. Return `best_val` when the queue is empty.",
]
# <<< HIDE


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
    # >>> SOLUTION
    best_val, best_depth = root.val, 0
    queue: deque[tuple[TreeNode, int]] = deque([(root, 0)])
    while queue:
        node, depth = queue.popleft()
        if depth > best_depth:  # the first node to come out at a new depth is the leftmost one of that level
            best_val, best_depth = node.val, depth
        if node.left is not None:
            queue.append((node.left, depth + 1))
        if node.right is not None:
            queue.append((node.right, depth + 1))
    return best_val
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(width) space for the queue.
# Why breadth first: it hands over the nodes level by level, each level from left to right. So the first node of
#   every level is its leftmost one, and the last level to start is the lowest.
# The twist is the strict `>`: with `>=` the answer would be overwritten by every later node of the same level and
#   end up as the rightmost node of the lowest level.
# A shorter trick: add the RIGHT child before the left one. Every level then comes out from right to left, and the
#   very last node to leave the queue is the answer. No depths are needed.
# Depth first also works: walk in pre-order with the depth passed down, and keep the first node that reaches a
#   depth greater than any seen before. The left subtree is walked first, so that node is the leftmost of its
#   level. It needs O(height) waiting calls, which the limit of about 1000 allows here (height <= 500).
# Common bug: walking down the left links only. In [1, 2, 3, None, None, 5, 6, 7] that path ends at 2, one level
#   above the answer.
# <<< HIDE
