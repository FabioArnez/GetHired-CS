# 07 · Trees

A binary tree question is almost always one of two traversals: a **depth-first recursion** that
combines answers from the two subtrees, or a **breadth-first sweep** level by level. The work is in
deciding what the recursive function returns, and in the base case. Binary search trees (BSTs) add
one fact worth knowing cold: an in-order traversal of a BST visits the values in sorted order.

## Recognise it

* The input is a `root` node, or a list that describes a tree.
* Words like **depth, height, path, ancestor, subtree, leaf, level, row, column, view**.
* "For every node ..." or "the longest / largest / deepest ...": a DFS that returns a summary of
  each subtree.
* "Level by level", "closest to the root", "the first X at each depth": BFS with a queue.
* "BST", "sorted", "k-th smallest", "validate": in-order traversal, or bounds passed down.

## The tree format used in this folder

Every file defines the same given helpers (the tests use them; do not edit them):

```python
@dataclass(eq=False)          # nodes compare and hash by identity, like LeetCode's TreeNode
class TreeNode:
    val: int
    left: TreeNode | None = None
    right: TreeNode | None = None

from_level_list([3, 9, 20, None, None, 15, 7])   # LeetCode-style level order, None = no child
to_level_list(root)                               # the inverse, trailing Nones trimmed
```

```
[3, 9, 20, None, None, 15, 7]  is        3
                                        / \
                                       9   20
                                          /  \
                                         15   7
```

`eq=False` matters: a plain `@dataclass` would make `==` compare whole subtrees and make nodes
unhashable, so `set()` or `dict` keyed by node would fail. With `eq=False` you can keep
`seen = {node}` or `parent = {child: parent}` as in LeetCode.

## Template 1: recursive DFS that returns a value (post-order)

```python
def solve(node: TreeNode | None) -> int:
    if node is None:
        return BASE                     # what an empty subtree contributes (0, True, None, ...)
    left = solve(node.left)             # trust the recursion: assume it is correct for subtrees
    right = solve(node.right)
    return combine(node.val, left, right)
```

Max depth (alg37): `BASE = 0`, `combine = 1 + max(left, right)`. Invert (alg38) swaps the two
results. Say out loud: *"solve(node) returns ... for the subtree rooted at node."* If you cannot
finish that sentence, you are not ready to code.

**Return one thing, track another.** When the answer can "bend" at any node (a path that goes up and
then down), the function returns what the PARENT needs and updates a best-so-far on the side:

```python
def diameter(root):
    best = 0
    def height(node):                   # returns: nodes on the longest downward path
        nonlocal best                   # without this, `best = ...` raises UnboundLocalError
        if node is None:
            return 0
        l, r = height(node.left), height(node.right)
        best = max(best, l + r)         # the path that bends here
        return 1 + max(l, r)            # only one arm can continue upwards
    height(root)
    return best
```

Same shape: diameter (alg39), max path sum, balanced-tree check, lowest common ancestor (alg43,
where the function returns "what I found below me").

## Template 2: pass constraints down (pre-order)

When a node's validity depends on ALL its ancestors, carry that information as arguments:

```python
def ok(node, low, high):                # every value in this subtree must lie in (low, high)
    if node is None:
        return True
    if not low < node.val < high:
        return False
    return ok(node.left, low, node.val) and ok(node.right, node.val, high)

ok(root, float("-inf"), float("inf"))  # validate a BST (alg42)
```

Other examples: path sums (pass the remaining target), vertical order (pass row and column, alg45).

## Template 3: BFS by level with a deque

```python
from collections import deque

def level_order(root):
    if root is None:
        return []
    out, queue = [], deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):     # len() read ONCE: exactly the nodes of this level
            node = queue.popleft()      # deque.popleft is O(1); list.pop(0) is O(n)
            level.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        out.append(level)
    return out
```

Variations: keep only the last node of each level (right side view, alg41), reverse every other
level (zig-zag), count levels (depth), stop at the first leaf (minimum depth).

## Template 4: iterative in-order with an explicit stack (BSTs)

```python
def inorder(root):
    stack, node = [], root
    while stack or node is not None:
        while node is not None:         # run down the left spine
            stack.append(node)
            node = node.left
        node = stack.pop()              # next value in sorted order
        yield node.val
        node = node.right
```

Use it to stop early (k-th smallest, alg44), to check that values increase (valid BST), or as a BST
iterator. It also avoids Python's recursion limit.

## DFS or BFS?

| Question asks about | Use |
|---|---|
| a value combined from subtrees (height, sums, balanced, diameter) | DFS, post-order |
| constraints from ancestors (bounds, path so far) | DFS, pre-order with arguments |
| sorted order in a BST | in-order (iterative stack) |
| levels, rows, "first at each depth", minimum depth | BFS with a deque |

Complexity is almost always O(n) time. Space is O(h) for DFS (h = height: about log n when balanced,
n for a chain) and O(w) for BFS (w = widest level, up to n / 2).

## Common bugs

1. **Missing or wrong base case.** Handle `None` first. An empty tree has depth 0, is a valid BST,
   has no levels (`[]`).
2. **Local checks that need global information.** `left.val < node.val < right.val` does not make a
   BST (alg42). Pass bounds down.
3. **Recursion limit.** Python stops at about 1000 nested calls. A tree built from sorted input is a
   chain; use an explicit stack or a queue when the depth can be large (alg44 tests a 5000-node chain).
4. **Nodes vs edges.** Depth counts nodes, diameter counts edges. State your convention.
5. **Truthiness of values.** `if node.val:` is False for 0. Test `node is not None`, or compare values
   explicitly.
6. **Values vs identity.** With repeated values, compare nodes with `is` (alg43).
7. **Overwriting a pointer you still need.** `root.left = f(root.right); root.right = f(root.left)`
   uses the new left. Use tuple assignment (alg38).
8. **State shared across calls.** A module-level list or a mutable default argument keeps data between
   test cases. Keep state local to the call.

## How to talk it through in an interview

1. Draw the example tree; ask about empty trees, duplicates, and whether it is a BST.
2. Pick the traversal and say why (subtree summary -> DFS; levels -> BFS).
3. Say what the recursive function returns, for the subtree rooted at `node`, in one sentence.
4. State the base case, then the combine step. Trace it on a three-node tree.
5. Give time O(n) and space O(h) or O(w), and mention the recursion limit if depth can be large.

## Exercises, easiest first

| Id | Exercise | What it adds |
|---|---|---|
| alg37 | Maximum Depth of a Binary Tree | the bare DFS template: base case + combine |
| alg38 | Invert a Binary Tree | modifying pointers while recursing |
| alg86 | Same Tree and Subtree of Another Tree | a DFS over two trees in lock-step; serialisation for O(n + m) |
| alg39 | Diameter of a Binary Tree | return one thing (height), track another (best path) |
| alg40 | Level-Order Traversal | BFS by level, `for _ in range(len(queue))` |
| alg41 | Right Side View | a BFS variation, and a tempting wrong shortcut |
| alg42 | Validate a Binary Search Tree | bounds passed down; the local-check trap |
| alg44 | k-th Smallest Element in a BST | iterative in-order, early stop, deep trees |
| alg43 | Lowest Common Ancestor | a recursion that reports what it found; identity, not value |
| alg45 | Vertical Order Traversal | coordinates + one sort on a tuple key; precise tie-breaking |
| alg46 | Serialise and Deserialise a Binary Tree | designing an unambiguous format; recursive parsing |
