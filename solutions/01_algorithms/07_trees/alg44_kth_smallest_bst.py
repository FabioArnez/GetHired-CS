"""alg44 · k-th Smallest Element in a BST  (medium · 20 min)

Pattern: iterative in-order traversal with an explicit stack    Similar: LeetCode 230
Why it matters: "in-order of a BST = sorted order" is the fact to know, and the iterative
in-order loop is the template to have in your fingers: it can stop early, it does not {{hit
Python's recursion limit :: overflow
the call stack}}, and it is the basis of BST iterators.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement `kth_smallest(root: TreeNode, k: int) -> int`: the k-th smallest value in a
binary search tree (1-indexed, so k = 1 is the minimum). Values are distinct and
1 <= k <= number of nodes.

The tree is NOT balanced and can be a chain of up to 10^4 nodes: a recursive traversal
would {{exceed Python's recursion limit (about 1000) :: need as many stack frames}}. Use an explicit stack.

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

# >>> HIDE
HINTS = [
    "In which traversal order do the values of a BST come out sorted?",
    "In-order (left, node, right) yields the values in increasing order: return the k-th one "
    "and stop. To avoid recursion, simulate the call stack yourself.",
    "node = root; loop: push node and go left until None; pop a node (it is the next smallest), "
    "decrement k and return its value if k == 0; then move to its right child.",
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


def kth_smallest(root: TreeNode, k: int) -> int:
    # >>> SOLUTION
    stack: list[TreeNode] = []  # ancestors whose own value and right subtree are still to visit
    node: TreeNode | None = root
    while stack or node is not None:
        while node is not None:  # everything smaller than `node` lives down its left spine
            stack.append(node)
            node = node.left
        node = stack.pop()  # nothing smaller is left unvisited: this is the next value in order
        k -= 1
        if k == 0:
            return node.val
        node = node.right  # the next values in order are in the right subtree
    raise ValueError("k is larger than the number of nodes")
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(h + k) time: the first pop happens after walking down h nodes, and each
#   later step is amortized O(1). O(h) extra space for the stack.
#
# Why iterative: Python's default recursion limit is about 1000 frames, and BSTs built from
# sorted input degenerate into chains. The explicit-stack loop above is worth memorizing; it
# is also exactly the BST iterator of LeetCode 173 (next() = the body of one outer iteration).
#
# Recursive version (fine for balanced trees): a generator makes early stopping easy.
#     def inorder(node):
#         if node:
#             yield from inorder(node.left); yield node.val; yield from inorder(node.right)
#     return next(itertools.islice(inorder(root), k - 1, None))
#
# Follow-ups interviewers like:
#   * The BST is modified often and k-th smallest is queried often? Store in every node the
#     size of its subtree (an order-statistic tree). Then walk down: if k <= size(left) go
#     left; if k == size(left) + 1 answer node; else k -= size(left) + 1 and go right. O(h).
#   * k-th largest? Reverse in-order (right, node, left).
#   * Two-sum in a BST (LeetCode 653)? Two iterators, one ascending and one descending, moving
#     like two pointers on a sorted array.
# Related: alg42 (in-order is strictly increasing iff valid BST), alg47 (k-th largest in an
# unsorted array with a heap).
# <<< HIDE
