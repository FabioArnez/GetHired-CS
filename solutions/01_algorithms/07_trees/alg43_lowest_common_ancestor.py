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

# >>> HIDE
HINTS = [
    "Brute force: record the root-to-p path and the root-to-q path, then take the last node "
    "they share. Correct and O(n), but it needs two passes and O(n) memory. Can one DFS decide?",
    "Let dfs(node) return p or q if it finds one of them in node's subtree (or the answer "
    "if it finds both), else None. When does node itself become the answer?",
    "dfs(node): if node is None or node is p or node is q: return node. left = dfs(node.left), "
    "right = dfs(node.right). If both are non-None, node is the LCA; otherwise return whichever "
    "is non-None.",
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


def lowest_common_ancestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
    # >>> SOLUTION
    def dfs(node: TreeNode | None) -> TreeNode | None:
        """p or q if exactly one of them is in this subtree, the LCA if both are, else None."""
        if node is None or node is p or node is q:
            # If node is p, we can stop: either q is below p (then p is the LCA), or q is
            # elsewhere and some ancestor will see p on one side and q on the other.
            return node
        left, right = dfs(node.left), dfs(node.right)
        if left is not None and right is not None:
            return node  # p and q are on different sides: this is where their paths split
        return left if left is not None else right  # pass up whatever was found (maybe None)

    return dfs(root)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(h) stack.
#
# Why it is correct: the first node (in post-order) that sees targets on both sides is the
# deepest node whose subtree contains both. If one target is an ancestor of the other, the
# search returns the ancestor as soon as it is reached, and no other node sees two sides.
#
# Pitfalls:
#   * Comparing values (node.val == p.val) breaks as soon as values repeat. Use `is`.
#   * With a @dataclass node, `==` is structural by default (it compares whole subtrees);
#     the given TreeNode uses eq=False so `==` and hashing are by identity, but `is` states
#     the intent.
#   * The short-cut return at p assumes BOTH nodes are in the tree. If q might be missing
#     (LeetCode 1644), you must finish the traversal and count how many targets were found.
#
# Alternatives:
#   * Parent pointers: BFS/DFS once to build parent = {child: parent}; walk up from p putting
#     ancestors in a set, then walk up from q until you hit the set. O(n) time and space, and
#     iterative (no recursion limit).
#   * Many queries on a static tree: Euler tour + sparse-table RMQ (O(1) per query) or binary
#     lifting (O(log n) per query after O(n log n) preprocessing).
#
# Follow-ups interviewers like:
#   * The tree is a BST (LeetCode 235)? Walk down from the root: if both values are smaller go
#     left, both larger go right, else the current node is the LCA. O(h), no recursion needed.
#   * Nodes have parent pointers and no root is given (LeetCode 1650)? Same as intersecting
#     two linked lists: two pointers that switch to the other start when they reach the top.
#   * Distance between two nodes? depth(p) + depth(q) - 2 * depth(lca).
# Related: alg39 (post-order recursion with a decision at the bend), alg42 (BST structure).
# <<< HIDE
