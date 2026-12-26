"""ltree05 · Ceiling in a Search Tree  (easy · 8 min)

Lesson: Binary search trees: the order is in the shape (learn/09_trees)
Kind: complete the missing lines. The walk down the tree is given.

Problem
-------
`root` is the root of a binary search tree with distinct values (or None for an empty tree): at every node, all
values in the left subtree are smaller and all values in the right subtree are larger. Return the ceiling of
`x`: the smallest value in the tree that is not smaller than `x`. Return None if every value is smaller than `x`.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    tree = from_level_list([8, 3, 10, 1, 6, None, 14])
    ceiling(tree, 4)    ->  6
    ceiling(tree, 6)    ->  6       (a value that is in the tree is its own ceiling)
    ceiling(tree, 9)    ->  10
    ceiling(tree, 0)    ->  1
    ceiling(tree, 15)   ->  None    (nothing is 15 or more)
    ceiling(None, 5)    ->  None

Aim for
-------
O(height) time: one path from the root, no walk of the whole tree. O(1) extra space. One test counts how many
node values you read in a large tree.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "A node whose value is at least x is a candidate. Could a better candidate (smaller, but still at least x) be "
    "in its right subtree? Could it be in its left subtree?",
    "At a candidate: store its value in `best`, then go LEFT, the only side where a smaller candidate can be.",
    "At a node that is smaller than x, the node and its whole left subtree are too small: go right, and leave "
    "`best` as it is.",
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


def ceiling(root: TreeNode | None, x: int) -> int | None:
    best: int | None = None  # the best candidate so far
    node = root  # 1. start at the root
    while node is not None:  # 4. stop at None
        if node.val >= x:  # 2. compare
            # 3a. node.val is a candidate. Remember it, then go to the side where a better one could be.
            # >>> SOLUTION
            best = node.val
            node = node.left
            # <<< SOLUTION
        else:
            # 3b. node.val is too small. Go to the side that is not ruled out.
            # >>> SOLUTION
            node = node.right
            # <<< SOLUTION
    return best


# >>> HIDE
# Notes
# -----
# Complexity: O(height) time, O(1) space. O(log n) only if the tree is balanced; a tree that is one long path
#   costs O(n).
# It is the floor of the lesson in a mirror: the test is `>=` where the floor has `<=`, and left and right swap.
# Why one variable is enough: after a candidate the walk goes left, where everything is smaller. So each new
#   candidate is smaller than the one before, and the last one stored is the best.
# Common bug: returning the first candidate. In [8, 3, 10, 1, 6, None, 14] the first candidate for x = 4 is 8,
#   but 6 is closer and is found two steps further down.
# Common bug: going right after a candidate. The right subtree only holds values that are larger still.
# With a sorted list the same answer is `nums[bisect.bisect_left(nums, x)]` (if that position exists).
# <<< HIDE
