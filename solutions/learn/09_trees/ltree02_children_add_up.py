"""ltree02 · Every Parent Is the Sum of Its Children  (easy · 15 min)

Lesson: Trees: a node, two smaller trees, one recursion (learn/09_trees)
Kind: write it yourself.

Problem
-------
Return True when every node of a binary tree that has at least one child holds exactly the sum of the values of
its children. A node with one child must hold that child's value. A leaf has no children and is never wrong, and
an empty tree (`root` is None) has no node that could be wrong.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    children_add_up(from_level_list([10, 4, 6, 1, 3]))              ->  True    (10 = 4 + 6 and 4 = 1 + 3)
    children_add_up(from_level_list([10, 4, 6, 1, 2]))              ->  False   (4 is not 1 + 2)
    children_add_up(from_level_list([9, 4, 5, None, None, 2, 2]))   ->  False   (5 is not 2 + 2)
    children_add_up(from_level_list([7, None, 7, 7]))               ->  True    (each parent has one child, a 7)
    children_add_up(from_level_list([5]))                           ->  True    (a leaf)
    children_add_up(from_level_list([]))                            ->  True

Constraints
-----------
0 <= number of nodes <= 10^4, height <= 500 (so recursion is fine). Values are integers and may be zero or
negative.

Aim for
-------
O(n) time, O(height) extra space. Do not change the tree.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "The three steps: what does an empty tree answer? Then ask both subtrees whether they are all right, and "
    "combine with a check of this node alone.",
    "The check of this node needs the values of its children. A child may be missing: never read `root.left.val` "
    "before you know that `root.left` is not None. A leaf needs no check at all.",
    "Add up the children that exist: start with `below = 0`, add `root.left.val` if there is a left child, the "
    "same on the right. The node is fine when it is a leaf or `root.val == below`.",
    "Combine with `and`: this node is fine, and `children_add_up(root.left)`, and `children_add_up(root.right)`. "
    "The empty tree must answer True, so that it leaves that `and` unchanged.",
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


def children_add_up(root: TreeNode | None) -> bool:
    # >>> SOLUTION
    if root is None:  # 1. empty tree: nothing in it breaks the rule
        return True
    if root.left is None and root.right is None:  # a leaf has no children to add up
        return True
    below = 0
    if root.left is not None:  # look at a child's value only when the child exists
        below += root.left.val
    if root.right is not None:
        below += root.right.val
    # 2. ask both subtrees, 3. combine: this node is right and so is everything below it
    return root.val == below and children_add_up(root.left) and children_add_up(root.right)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(height) space for the waiting calls. `and` stops at the first False, so a tree that
#   breaks the rule near the root is answered early.
# The twists: (1) the answer is yes-or-no, so the empty tree answers True, the value that leaves `and` unchanged;
#   (2) the check of a node reads its children's values, and a child may be missing. `root.left.val` on a node
#   with only a right child raises AttributeError: 'NoneType' object has no attribute 'val'.
# The leaf test must come before the comparison: a leaf holding 5 has `below == 0`, and 5 != 0 would wrongly
#   fail it.
# Common bug: checking only the root, or returning the result of the left subtree without asking the right one.
# Here a check of each node against its own children is the whole rule. That is not true of every rule about
#   trees: the search-tree rule of the third lesson of this module speaks about whole subtrees.
# <<< HIDE
