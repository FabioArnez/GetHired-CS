"""ltree07 · Nodes That Equal Everything Below Them  (easy · 8 min)

Lesson: Return one thing, record another (learn/09_trees)
Kind: complete the missing lines. The recursion is given.

Problem
-------
Return the number of nodes of a binary tree whose value is equal to the sum of the values of all the nodes
below them. "Below" means the whole left subtree and the whole right subtree, not only the children. Nothing
is below a leaf, and the sum of nothing is 0, so a leaf counts exactly when it holds 0. An empty tree (`root` is
None) has no such node.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    equal_to_sum_below(from_level_list([12, 3, 6, 1, 2]))         ->  2    (3 = 1 + 2, and 12 = 3 + 1 + 2 + 6)
    equal_to_sum_below(from_level_list([9, 3, 6, 1, 2]))          ->  1    (only the 3; below the 9 lies 12, not 9)
    equal_to_sum_below(from_level_list([5, 0, 5]))                ->  2    (the leaf 0, and 5 = 0 + 5 at the root)
    equal_to_sum_below(from_level_list([]))                       ->  0

Aim for
-------
O(n) time: every node is visited once, and no subtree is added up a second time. O(height) extra space.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Two different numbers are in play. What does the parent of this node need from it, to do its own check? And "
    "what does the caller of `equal_to_sum_below` want in the end?",
    "Step 3: `left` and `right` are the sums of the two subtrees, so everything below this node adds up to "
    "`left + right`. Compare that with `node.val`, and add 1 to `found` when they are equal.",
    "Step 4: the parent needs the sum of this whole subtree, with this node in it: `left + right + node.val`. "
    "It is the same whether or not the node was counted.",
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


def equal_to_sum_below(root: TreeNode | None) -> int:
    found = 0  # the record: how many nodes have passed the check so far

    def total(node: TreeNode | None) -> int:
        """Return the sum of all the values in the subtree of `node`."""
        nonlocal found
        if node is None:  # 1. empty tree
            return 0
        left = total(node.left)  # 2. ask both subtrees
        right = total(node.right)
        # 3. record: if this node is equal to the sum of everything below it, count it in `found`.
        # >>> SOLUTION
        if node.val == left + right:
            found += 1
        # <<< SOLUTION
        # 4. return what the parent needs.
        # >>> SOLUTION
        return left + right + node.val
        # <<< SOLUTION

    total(root)
    return found


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, because every node is visited once and adds up two finished sums. O(height) space for
#   the calls that wait.
# The twist: the record is a count, not a best value. Every node that passes the check adds 1, so there is
#   nothing to compare with, and `found` starts at 0.
# The check needs the sum BELOW the node (`left + right`), and the parent needs the sum of the subtree WITH the
#   node (`left + right + node.val`). Returning `left + right` is the usual slip: every level then loses its values.
# The other usual slip is to return `found`. The parent would add up counts and compare its value with them.
# Do not confuse this with a check against the children alone. In [12, 3, 6, 1, 2] the children of 12 add up to 9,
#   and everything below 12 adds up to 12.
# The slow version calls a separate `total` on both subtrees of every node: O(n^2) on a tree that is one long path.
# <<< HIDE
