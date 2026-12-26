"""alg46 · Serialise and Deserialise a Binary Tree  (hard · 35 min)

Pattern: pre-order DFS with null markers + a token iterator      Similar: LeetCode 297
Why it matters: a design question in miniature. You choose a format, argue why it is
unambiguous, and write both directions so they agree. The same thinking applies to
checkpoint formats, wire protocols and caching model outputs.

Problem
-------
`TreeNode`, `from_level_list` and `to_level_list` are given below the hints (the tests
use them to build trees from LeetCode-style level-order lists, where None marks a missing
child).

Implement two functions:
  * `serialize(root: TreeNode | None) -> str` encodes a tree (possibly empty) as a string;
  * `deserialize(data: str) -> TreeNode | None` rebuilds a tree with the same shape and values.

Any format is allowed; the tests only check the round trip:
to_level_list(deserialize(serialize(root))) == to_level_list(root).
Rules:
  * Values are arbitrary ints (negative, multi-digit) and may repeat.
  * The string must carry all the information: no globals, caches or class attributes that
    remember trees between calls.
  * Do not call from_level_list / to_level_list inside your functions (they already solve
    half the problem; the tests forbid it). Design your own format.

Examples
--------
    s = serialize(from_level_list([1, 2, 3, None, None, 4, 5]))    # e.g. "1,2,#,#,3,4,#,#,5,#,#"
    to_level_list(deserialize(s))  ->  [1, 2, 3, None, None, 4, 5]
    deserialize(serialize(None))   ->  None

Constraints
-----------
0 <= number of nodes <= 10^4, depth <= 500.

Aim for
-------
O(n) time and space for both directions. Build the string with "".join / ",".join, not
repeated += in a loop.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

# >>> HIDE
HINTS = [
    "A pre-order list of values alone is ambiguous: [1, 2] could be 2 as a left or a right child. "
    "What extra information removes the ambiguity?",
    "Write a marker (say '#') for every missing child. Pre-order with null markers pins down the "
    "tree exactly: e.g. 1,2,#,#,#  vs  1,#,2,#,#.",
    "{{serialize: pre-order DFS appending str(val) or '#', then ','.join. deserialize: tokens = "
    "iter(data.split(',')); build(): t = next(tokens); if t == '#': return None; node = "
    "TreeNode(int(t)); node.left = build(); node.right = build(); return node. :: serialize: "
    "pre-order DFS appending to_string(val) or '#', and ',' after each. deserialize: put the text in "
    "an istringstream; build(): getline(in, t, ','); if t is '#': return nullptr; node = new "
    "TreeNode(stoi(t)); node->left = build(); node->right = build(); return node. :: serialize: "
    "pre-order DFS pushing the value or '#', and ',' after each. deserialize: tokens = "
    "data.split(','), passed along as a &mut iterator; build(tokens): t = tokens.next(); if t is "
    "'#': None; otherwise a TreeNode with that value, left = build(tokens), then right = "
    "build(tokens).}}",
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


def serialize(root: TreeNode | None) -> str:
    # >>> SOLUTION
    tokens: list[str] = []

    def write(node: TreeNode | None) -> None:
        if node is None:
            tokens.append("#")  # the null marker is what makes pre-order unambiguous
            return
        tokens.append(str(node.val))  # node first (pre-order) ...
        write(node.left)  # ... then the whole left subtree ...
        write(node.right)  # ... then the whole right subtree

    write(root)
    return ",".join(tokens)  # "#" for the empty tree
    # <<< SOLUTION


def deserialize(data: str) -> TreeNode | None:
    # >>> SOLUTION
    tokens = iter(data.split(","))  # an iterator: every build() call consumes the next token

    def build() -> TreeNode | None:
        token = next(tokens)
        if token == "#":
            return None
        node = TreeNode(int(token))
        # Same order as serialize: the tokens right after a node describe its left subtree,
        # and the left subtree's markers tell us exactly where it ends.
        node.left = build()
        node.right = build()
        return node

    return build()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and space for both functions (n values + n + 1 null markers).
#
# Why the format is unambiguous: in pre-order with null markers, every subtree is encoded as
# "value, <left encoding>, <right encoding>" or "#". A recursive-descent parser therefore
# knows exactly where each subtree ends; no lengths or brackets are needed. (A string of the
# form node, left, right is a prefix code: no valid encoding is a prefix of another.)
#
# Pitfalls:
#   * Values as single characters: "-12" or "105" must survive, so separate tokens (",").
#   * Pre-order WITHOUT null markers is ambiguous; you would need a second traversal
#     (pre-order + in-order, LeetCode 105), which also requires distinct values.
#   * Using an index variable shared across recursive calls needs `nonlocal`; an iterator
#     (next(tokens)) avoids the bookkeeping.
#   * Recursion depth: fine for depth <= 500. For degenerate trees, use the level-order format
#     (BFS with a queue on both sides, like the given helpers) or an explicit stack.
#   * s += piece in a loop can be O(n^2) in general (CPython sometimes optimises it); collect
#     pieces in a list and join once.
#
# Follow-ups interviewers like:
#   * Make it compact? Binary encoding (struct.pack) with a bitmask for which children exist;
#     or, for a BST, pre-order WITHOUT markers suffices (LeetCode 449): the BST property tells
#     you where the left subtree ends (values below the current upper bound).
#   * N-ary tree? Write the child count after each value ("val,count,children...").
#   * Level-order format instead? Identical to the LeetCode lists: BFS emitting '#' for missing
#     children; deserialise by attaching two tokens per dequeued node. Iterative both ways.
# Related: alg40 (BFS by level), alg55 (copying a graph, which also needs a node -> copy map),
# alg84 (length-prefixed framing for a list of strings), alg86 (serialisation to test subtrees).
# <<< HIDE
