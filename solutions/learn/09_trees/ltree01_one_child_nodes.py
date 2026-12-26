"""ltree01 · Nodes With Exactly One Child  (easy · 8 min)

Lesson: Trees: a node, two smaller trees, one recursion (learn/09_trees)
Kind: complete the missing lines. The three steps are marked.

Problem
-------
Return the number of nodes of a binary tree that have exactly one child: a left child and no right child, or a
right child and no left child. An empty tree (`root` is None) has no such node.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    one_child_nodes(from_level_list([5, 9, 2, 4, None, None, 6]))   ->  2     (9 has only 4, and 2 has only 6)
    one_child_nodes(from_level_list([1, 2, 3]))                     ->  0     (1 has two children)
    one_child_nodes(from_level_list([1, None, 2, None, 3]))         ->  2     (1 and 2; the leaf 3 has no child)
    one_child_nodes(from_level_list([]))                            ->  0

Aim for
-------
O(n) time: every node is visited once. O(height) extra space for the calls that wait.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Step 1: how many nodes with exactly one child does an empty tree have?",
    "Step 3 has two parts. First decide about this node alone: is exactly one of `root.left` and `root.right` "
    "None? Then add that 0 or 1 to the two answers you already have.",
    "`(root.left is None) != (root.right is None)` is True exactly when one child is missing and the other is "
    "there. The combine step is `return left + right + 1` in that case and `return left + right` otherwise.",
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


def one_child_nodes(root: TreeNode | None) -> int:
    # 1. empty tree: what is the answer for None?
    if root is None:
        # >>> SOLUTION
        return 0
        # <<< SOLUTION
    # 2. ask both subtrees
    left = one_child_nodes(root.left)
    right = one_child_nodes(root.right)
    # 3. combine with the node itself: add 1 if this node has exactly one child.
    # >>> SOLUTION
    here = 1 if (root.left is None) != (root.right is None) else 0
    return left + right + here
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(height) space for the waiting calls.
# The twist is in the combine step: the node adds 1 only sometimes, and the test looks at the node's LINKS, not at
#   the answers of the subtrees. `left` and `right` are counts for the subtrees; whether the node has a child is a
#   different question (a child that is a leaf has a count of 0 and is still a child).
# The test never reads `root.left.val`, so no link has to be checked before it is followed.
# A leaf has two missing children and a full node has none: both give `False != False` or `True != True`, so 0.
# The same skeleton counts the leaves (`both None`) or the full nodes (`neither None`): only the test changes.
# <<< HIDE
