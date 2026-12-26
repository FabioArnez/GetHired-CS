"""ltree08 · The Largest All-Even Subtree  (medium · 15 min)

Lesson: Return one thing, record another (learn/09_trees)
Kind: write it yourself.

Problem
-------
A subtree is a node together with everything below it. Return the number of nodes in the largest subtree of a
binary tree in which every value is even. If there is no such subtree, or if the tree is empty (`root` is None),
return 0.

The whole subtree has to be even: a node with an even value and an odd value somewhere below it does not
qualify, but a smaller subtree further down may.

Given helpers (not part of the exercise): `TreeNode(val, left=None, right=None)`; `from_level_list([...])` builds
a tree from its values level by level, with None for a missing child, and returns the root; `to_level_list(root)`
is its inverse.

Examples
--------
    largest_even_subtree(from_level_list([3, 4, 6, 2, 8, None, 5]))   ->  3    (4 with 2 and 8; below the 6 is a 5)
    largest_even_subtree(from_level_list([2, 4, 6]))                  ->  3    (the whole tree)
    largest_even_subtree(from_level_list([2, 1, None, 4, 6]))         ->  1    (the leaf 4, or the leaf 6)
    largest_even_subtree(from_level_list([7, 5, 9]))                  ->  0
    largest_even_subtree(from_level_list([]))                         ->  0

Constraints
-----------
0 <= number of nodes <= 10^4, height <= 500 (so recursion is fine). Values are integers and may be zero (which is
even) or negative.

Aim for
-------
O(n) time: one walk. O(height) extra space. One test counts how many node values you read in a tree that is one
long path, and a solution that checks every subtree from scratch fails it.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Suppose the calls on both children of a node have finished. What do you have to know about each child's "
    "subtree to decide whether this node's subtree is all even, and how large it is?",
    "Two things: whether everything in it is even, and how many nodes it has. One number can say both: the size "
    "if the subtree is all even, and -1 if it is not. An empty subtree answers 0: there is nothing odd in it.",
    "The answer to the problem is a different number: the largest size seen at any node. Keep it in a variable "
    "outside the recursion (`nonlocal`) and compare whenever a subtree turns out to be all even.",
    "Ask both subtrees first, even when the node itself is odd: the largest subtree may lie below an odd node. Then: "
    "if `left == -1` or `right == -1` or the value is odd, return -1. Otherwise the size is `left + right + 1`: record "
    "it, and return it.",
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


def largest_even_subtree(root: TreeNode | None) -> int:
    # >>> SOLUTION
    best = 0  # the record: the size of the largest all-even subtree seen so far

    def even_size(node: TreeNode | None) -> int:
        """Return the number of nodes in the subtree of `node` if all its values are even, and -1 otherwise."""
        nonlocal best
        if node is None:  # 1. empty tree: no nodes, and nothing odd in it
            return 0
        left = even_size(node.left)  # 2. ask both subtrees, whatever this node holds
        right = even_size(node.right)
        if left == -1 or right == -1 or node.val % 2 != 0:
            return -1  # an odd value spoils this subtree and every subtree above it
        size = left + right + 1
        best = max(best, size)  # 3. record
        return size  # 4. return what the parent needs

    even_size(root)
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, one visit per node. O(height) space for the calls that wait.
# The twist: the parent needs two facts about each child, "all even?" and "how many nodes?". A marker that can
#   never be a size (-1) packs both into one number. A pair such as (True, 3) says the same with more words.
# An empty subtree must answer 0 and not -1. With -1 no leaf would ever qualify, and the answer would always be 0.
# The usual bug: testing the node first and returning -1 for an odd value before the two calls. The subtrees below
#   an odd node are then never visited, and [3, 4, 6, 2, 8, None, 5] gives 0. Post-order is not a detail here.
# The other usual bug: returning `best`. It is a size that belongs to some subtree further down, and the parent
#   would add 1 to it although the odd value in between makes its own subtree worthless.
# The slow version asks "is this subtree all even?" and "how large is it?" from scratch at every node. On a path
#   of n even values that is about n^2 / 2 looks.
# In Python -1 % 2 is 1 and -4 % 2 is 0, so `% 2 != 0` finds the odd values among negative numbers too. In Java
#   and C++ -1 % 2 is -1: there `% 2 == 1` would miss it, and `!= 0` is right.
# Follow-up: "return the root of that subtree, not its size." Record the node next to `best`, when it changes.
# <<< HIDE
