"""alg38 · Invert a Binary Tree  (easy · 10 min)

Pattern: recursive DFS that rewires pointers                    Similar: LeetCode 226
Why it matters: a two-minute warm-up that checks you can modify a structure while you
recurse over it without clobbering a pointer you still need. The same care is needed in
any in-place tree or graph rewrite.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `invert_tree(root: TreeNode | None) -> TreeNode | None` that mirrors the tree:
at every node, the left and right subtrees swap places. Return the root of the mirrored
tree (None for an empty tree). Rewiring the existing nodes in place is expected; no new
nodes are needed.

Examples
--------
    to_level_list(invert_tree(from_level_list([4, 2, 7, 1, 3, 6, 9])))  ->  [4, 7, 2, 9, 6, 3, 1]
    to_level_list(invert_tree(from_level_list([1, 2, None, 3])))        ->  [1, None, 2, None, 3]
    invert_tree(from_level_list([]))                                    ->  None

Constraints
-----------
0 <= number of nodes <= 10^4, depth <= 500.

Aim for
-------
O(n) time, O(h) extra space.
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


def invert_tree(root: TreeNode | None) -> TreeNode | None:
    # TODO: your code here
    raise NotImplementedError
