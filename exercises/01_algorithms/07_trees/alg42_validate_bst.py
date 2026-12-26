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
    # TODO: your code here
    raise NotImplementedError
