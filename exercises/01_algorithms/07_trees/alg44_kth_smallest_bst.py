"""alg44 · k-th Smallest Element in a BST  (medium · 20 min)

Pattern: iterative in-order traversal with an explicit stack    Similar: LeetCode 230
Why it matters: "in-order of a BST = sorted order" is the fact to know, and the iterative
in-order loop is the template to have in your fingers: it can stop early, it does not hit
Python's recursion limit, and it is the basis of BST iterators.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `kth_smallest(root: TreeNode, k: int) -> int`: the k-th smallest value in a
binary search tree (1-indexed, so k = 1 is the minimum). Values are distinct and
1 <= k <= number of nodes.

The tree is NOT balanced and can be a chain of up to 10^4 nodes: a recursive traversal
would exceed Python's recursion limit (about 1000). Use an explicit stack.

Examples
--------
    kth_smallest(from_level_list([3, 1, 4, None, 2]), 1)              ->  1
    kth_smallest(from_level_list([5, 3, 6, 2, 4, None, None, 1]), 3)  ->  3

Constraints
-----------
1 <= k <= number of nodes <= 10^4; depth up to 10^4.

Aim for
-------
O(h + k) time (stop as soon as the k-th value is reached), O(h) extra space.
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


def kth_smallest(root: TreeNode, k: int) -> int:
    # TODO: your code here
    raise NotImplementedError
