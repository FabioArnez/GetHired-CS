"""alg42 · Validate a Binary Search Tree  (medium · 20 min)

Pattern: DFS passing (low, high) bounds down                    Similar: LeetCode 98
Why it matters: the textbook "local check is not enough" question. Comparing each node
with its children looks right and is wrong; the fix (pass constraints down the recursion)
is the same idea as propagating intervals or invariants through any recursive structure.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `is_valid_bst(root: TreeNode | None) -> bool`. A tree is a valid binary search
tree (BST) when, for EVERY node v:
  * every value in v's left subtree is strictly smaller than v.val, and
  * every value in v's right subtree is strictly larger than v.val.
Equal values are therefore not allowed anywhere. The empty tree is a valid BST. Values are
arbitrary Python ints (they may be huge or negative).

Examples
--------
    is_valid_bst(from_level_list([2, 1, 3]))                     ->  True
    is_valid_bst(from_level_list([5, 1, 4, None, None, 3, 6]))   ->  False   # 4 < 5 on the right
    is_valid_bst(from_level_list([5, 4, 6, None, None, 3, 7]))   ->  False   # 3 is below 6 but < 5
    is_valid_bst(from_level_list([2, 2]))                        ->  False   # duplicates not allowed

Constraints
-----------
0 <= number of nodes <= 10^4, depth <= 500.

Aim for
-------
O(n) time, O(h) extra space, a single pass.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "Check [5, 4, 6, None, None, 3, 7]: every node is correct relative to its own children. "
    "Why is it still not a BST?",
    "Each node must lie in an open interval (low, high) inherited from ALL its ancestors, not "
    "only its parent. The root's interval is (-inf, +inf).",
    "Recurse with ok(node, low, high): None -> True; if not low < node.val < high -> False; "
    "else ok(node.left, low, node.val) and ok(node.right, node.val, high). "
    "(Alternative: an in-order traversal must be strictly increasing.)",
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


def is_valid_bst(root: TreeNode | None) -> bool:
    # >>> SOLUTION
    def ok(node: TreeNode | None, low: float, high: float) -> bool:
        """Is every value in this subtree strictly inside the open interval (low, high)?"""
        if node is None:
            return True
        if not low < node.val < high:
            return False
        # Going left tightens the upper bound, going right tightens the lower bound; the
        # other bound is inherited from the ancestors, which is what the local check misses.
        return ok(node.left, low, node.val) and ok(node.right, node.val, high)

    # Infinite floats compare correctly with any int, so there is no "INT_MIN" sentinel to trip on.
    return ok(root, float("-inf"), float("inf"))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(h) stack; it stops at the first violation.
#
# Pitfalls:
#   * The classic wrong answer checks node.left.val < node.val < node.right.val only. The tree
#     [5, 4, 6, None, None, 3, 7] passes that check but 3 sits in the right subtree of 5.
#   * Sentinels: in C++/Java people use INT_MIN/INT_MAX as the initial bounds and then fail on a
#     node whose value IS INT_MIN/INT_MAX. Use None (no bound) or float("inf"). With huge Python
#     ints (beyond 2^53), float("inf") still compares correctly, but finite float bounds would not.
#   * Strict vs non-strict: ask whether duplicates are allowed and on which side. Here they are not.
#
# In-order alternative: a BST read in-order (left, node, right) is strictly increasing.
#     prev = None
#     for each value v in in-order (iterative stack, see alg44):
#         if prev is not None and v <= prev: return False
#         prev = v
#   Same O(n); it is also the basis of "recover a BST where two nodes were swapped" (LeetCode 99:
#   find the two places where the in-order sequence decreases).
#
# Follow-ups interviewers like:
#   * Largest BST subtree (LeetCode 333)? Post-order returning (is_bst, size, min, max) per
#     subtree: O(n) instead of validating every subtree from scratch.
#   * Iterative version? A stack of (node, low, high) triples; order does not matter.
# Related: alg44 (iterative in-order), alg39 (post-order that returns a summary).
# <<< HIDE
