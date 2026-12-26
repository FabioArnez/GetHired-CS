"""alg43 · Lowest Common Ancestor  (medium · 25 min)

Pattern: post-order DFS that reports what it found              Similar: LeetCode 236
Why it matters: a favourite because the elegant solution is short but needs a precise
argument for why it is correct. Being able to state what your recursive function returns
("the LCA if both are below me, else whichever target I found, else None") is the skill.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `lowest_common_ancestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode`.
`p` and `q` are references to nodes of the tree rooted at `root` (possibly the same node).
Return the lowest (deepest) node that has both p and q as descendants, where a node counts
as a descendant of itself.

The tree is a general binary tree, NOT a BST, and values may repeat: compare nodes by
identity (`node is p`), never by value.

Examples
--------
    tree = from_level_list([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4])
    # write node(v) for the node holding value v
    lowest_common_ancestor(tree, node(5), node(1))  ->  node(3)
    lowest_common_ancestor(tree, node(5), node(4))  ->  node(5)    # a node is its own descendant
    lowest_common_ancestor(tree, node(7), node(7))  ->  node(7)

Constraints
-----------
1 <= number of nodes <= 10^4, depth <= 500. p and q are always in the tree.

Aim for
-------
O(n) time, O(h) extra space, one traversal.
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


def lowest_common_ancestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
    # TODO: your code here
    raise NotImplementedError
