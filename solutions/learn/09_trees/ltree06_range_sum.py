"""ltree06 · Sum of the Values in a Range  (easy · 15 min)

Lesson: Binary search trees: the order is in the shape (learn/09_trees)
Kind: write it yourself.

Problem
-------
`root` is the root of a binary search tree with distinct values (or None for an empty tree): at every node, all
values in the left subtree are smaller and all values in the right subtree are larger. Return the sum of all
values `v` in the tree with `lo <= v <= hi`. If no value lies in the range, the sum is 0.

Use the order of the tree: a subtree that cannot hold a value of the range must not be visited. One test counts
how many node values you read in a large tree, and a walk over every node fails it.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    tree = from_level_list([8, 3, 10, 1, 6, None, 14])
    range_sum(tree, 3, 8)      ->  17      (3 + 6 + 8)
    range_sum(tree, 4, 5)      ->  0       (no value lies in the range)
    range_sum(tree, 9, 100)    ->  24      (10 + 14)
    range_sum(tree, 6, 6)      ->  6
    range_sum(None, 1, 9)      ->  0

Constraints
-----------
0 <= number of nodes <= 10^5, height <= 500 (so recursion is fine). Values are integers and may be negative.
`lo` may be larger than `hi`: then the range is empty.

Aim for
-------
O(height + k) time, where k is the number of values in the range.

Similar: LeetCode 938
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Start from the three steps for a sum: empty tree, ask both subtrees, combine. Then ask at each node: can I "
    "know, from this node's value alone, that one of its subtrees holds nothing in the range?",
    "If the node's value is smaller than `lo`, the node and everything in its LEFT subtree are below the range. "
    "Only the right subtree can add anything.",
    "If the node's value is larger than `hi`, the node and its whole RIGHT subtree are above the range: return "
    "the answer of the left subtree alone.",
    "Otherwise the node is in the range: its value, plus the answers of both subtrees. Three cases after the "
    "base case, in that order.",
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


def range_sum(root: TreeNode | None, lo: int, hi: int) -> int:
    # >>> SOLUTION
    if root is None:  # empty tree
        return 0
    if root.val < lo:  # the node and its whole left subtree lie below the range
        return range_sum(root.right, lo, hi)
    if root.val > hi:  # the node and its whole right subtree lie above the range
        return range_sum(root.left, lo, hi)
    return root.val + range_sum(root.left, lo, hi) + range_sum(root.right, lo, hi)  # in the range: ask both
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(height + k) time, where k is the number of values in the range. The calls go down two paths, one
#   towards `lo` and one towards `hi`, and visit what lies between them. O(height) space for the waiting calls.
# The twist: the range has two ends, so there are two ways for a node to rule out a subtree. A node below the
#   range rules out its LEFT subtree, a node above the range rules out its RIGHT one. `count_smaller` in the
#   lesson had only the second case.
# A walk that visits every node and adds up the values in the range gives the same sums in O(n) per call. On a
#   balanced tree of 32 767 nodes and a narrow range that is about 32 767 visits where about 40 are enough.
# An empty range (lo > hi) needs no special case: every node is then below `lo` or above `hi`, and nothing is
#   ever added.
# Follow-up: count the values in the range in O(height), without the k. That needs every node to store the size
#   of its subtree, which a plain TreeNode does not.
# With a sorted list: two calls of `bisect` give the two ends of the range, and a list of running totals
#   (lesson on prefix sums) gives the sum between them in O(log n).
# <<< HIDE
