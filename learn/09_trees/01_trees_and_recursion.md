+++
id = "tree1"
title = "Trees: a node, two smaller trees, one recursion"
minutes = 45
tier = "core"
requires = ["rec1", "link1"]
leads_to = ["alg37", "alg38", "alg86"]
summary = "Read a binary tree and compute over it in three steps: empty tree, ask both subtrees, combine."
+++

**After this lesson you can** read a binary tree and name its parts, and write a function that computes
something over a whole tree with one recursion of three steps: the empty tree, ask both subtrees, combine.

## Start with a guess

The question below uses a class with three fields and a function that calls itself. Both are explained in this
lesson. Try the question first: a wrong guess costs nothing, and having tried makes the explanation stick.

::: predict
Every `TreeNode` holds a value and two links, `left` and `right`, each to another node or to `None`. Work out
what this program prints.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def mystery(node):
    if node is None:
        return 0
    return mystery(node.left) + mystery(node.right) + 1

root = TreeNode(5, TreeNode(9, TreeNode(4)), TreeNode(2))
print(mystery(root))
```

`mystery` counts the nodes. A call on a node adds 1, for that node, to what the calls on its two links return,
and a call on `None` returns 0. There are four nodes: 5, 9, 4 and 2. If you answered 20, you added the values,
but the function never reads `val`. If you answered 3, you counted the levels of the tree (5, then 9 and 2, then
4) and not its nodes.
:::

## A node with two links

In the lesson on linked lists (link1) a node was an object with a value and one link, `next`. A tree node has a
value and **two** links, `left` and `right`. A reminder of what the class says: it is a recipe for objects with
named fields. `TreeNode(8)` makes one object whose fields are `val`, `left` and `right`; `node.val` reads a
field, and `node.left = other` changes one. A field does not contain the other node. It is a name tied to it, as
in the lesson on names and objects (run1), and `None` in a link means "nothing there".

```python run
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val        # the value this node holds
        self.left = left      # the node below it on the left, or None
        self.right = right    # the node below it on the right, or None

root = TreeNode(8)
root.left = TreeNode(3)
root.right = TreeNode(10)
root.left.right = TreeNode(6)

print(root.val, root.left.val, root.left.right.val)
print(root.right.left)
```

Run it. `root.left.right.val` follows two links and then reads a value. `root.right.left` is `None`: the node 10
has nothing on its left. Now add the line `print(root.right.left.val)` at the end and run again. Python raises
`AttributeError: 'NoneType' object has no attribute 'val'`, because there is no node to read from. With trees
this error always means the same thing: a link was `None`, and the code did not check.

The second and third arguments of `TreeNode(...)` are the two links, so the same tree can be built in one
expression. Read it from the inside out:

```python
root = TreeNode(8, TreeNode(3, None, TreeNode(6)), TreeNode(10))
```

```text
        8
      /   \
     3     10
      \
       6
```

## The words for the parts of a tree

A tree is drawn with its start at the top. This one is used for the rest of the lesson:

```text
            5              depth 0
          /   \
         9     2           depth 1
        / \     \
       4   7     6         depth 2
          /
         1                 depth 3
```

- The **root** is the node at the top, the only node that no link points to: 5. A program holds a tree by
  holding its root, as it holds a linked list by its head.
- The nodes that a node links to are its **children**: 9 is the left child of 5, and 2 is its right child. 5 is
  the **parent** of 9 and of 2. Every node except the root has exactly one parent. In a **binary tree** a node
  has at most two children.
- A **leaf** is a node without children: 4, 1 and 6.
- A node together with everything below it is a **subtree**. The subtree of 9 has the nodes 9, 4, 7 and 1. It is
  a tree in its own right, with 9 as its root.
- The **depth** of a node is the number of links on the way down to it from the root: 5 has depth 0, 7 has
  depth 2, and 1 has depth 3.
- The **height** of a tree is the depth of its deepest node: 3 for this tree.

Some books and sites count the nodes on the way down where this course counts the links, so all their numbers
are larger by one. alg37 in the gym does that. Read how a problem counts before you answer it.

::: quiz
Here is a binary tree.

```text
          7
        /   \
       2     8
      / \
     6   3
          \
           4
```

Which line names its leaves and its height? The height is the number of links from the root down to the deepest
node.

- [ ] Leaves: 6, 3 and 8. Height: 3. :: A leaf has no children. Look again at what hangs below 3.
- [ ] Leaves: 6 and 4. Height: 3. :: A leaf does not have to be on the lowest level. Check every node for children, also the ones near the top.
- [x] Leaves: 6, 4 and 8. Height: 3. :: Right. 6, 4 and 8 have no children, and the deepest node, 4, is three links below the root: 7 to 2, 2 to 3, 3 to 4.
- [ ] Leaves: 6, 4 and 8. Height: 4. :: Count again how far down the deepest node is: the links on the way from 7 to 4, not the nodes.
:::

## A tree is a node and two smaller trees

A linked list is walked with one loop: use the node, step to `next`, stop at `None`. On a tree that loop is
stuck at the first node with two children. Whichever link it follows, the subtree behind the other link is lost,
unless something remembers to come back for it. The way out starts with another look at the drawing.

Look at the lesson's tree again and cover the root with a finger. Two trees are left: the subtree of 9 and the
subtree of 2. Cover the 2 as well and you find nothing on its left and the one-node tree 6 on its right. That
gives a definition of a binary tree that is short enough to remember:

**A tree is either empty (`None`), or a node with a left tree and a right tree.**

The definition mentions itself, and that is why recursion fits a tree so well. A reminder from the recursion
lesson (rec1): a recursive function has a **base case**, an input so small that it answers without calling
itself, and for every other input it calls itself on something smaller and trusts the answer that comes back.
The definition of a tree hands you both parts. So a function over a tree has three steps:

1. **Empty tree.** The base case. What is the answer for `None`?
2. **Ask both subtrees.** Call the function on `node.left` and on `node.right`. Each is a smaller tree, so trust
   the two answers.
3. **Combine.** Put the two answers together with the node itself.

Take counting the nodes. An empty tree has 0 nodes. A tree that is not empty has the nodes of its left subtree,
the nodes of its right subtree, and one more: its root.

```python
def count(node):
    if node is None:              # 1. empty tree
        return 0
    left = count(node.left)       # 2. ask both subtrees
    right = count(node.right)
    return left + right + 1       # 3. combine with the node itself
```

This is the function of the opening question, with a name for each part. Notice what it does not contain: no
loop over "all the nodes", and no decision about the order in which to go through them. You answer for one node,
on the assumption that the answers for its two smaller trees are already right. Nothing is lost either: while
the call on `node.left` runs, the call on `node` waits, and when the answer comes back it goes on to
`node.right`.

Here is every call on a node of the lesson's tree, in the order in which the calls finish:

| call on node | its left subtree answers | its right subtree answers | it returns |
|---|---|---|---|
| 4 | 0 | 0 | 1 |
| 1 | 0 | 0 | 1 |
| 7 | 1 | 0 | 2 |
| 9 | 1 | 2 | 4 |
| 6 | 0 | 0 | 1 |
| 2 | 0 | 1 | 2 |
| 5 | 4 | 2 | 7 |

A call can only finish after the two calls it made have finished. So the leaves finish first and the root
finishes last, although the root's call was the first to start.

The same three steps answer other questions. For the sum of the values, the empty tree still answers 0, and the
combine step adds `node.val` where `count` added 1. Step through it. The drawing rings the node whose call is
running and draws the nodes whose calls are waiting with a dashed ring. Three times the view asks what a call is
about to return.

::: trace calls=total
Each call waits on line 10 or 11 until the call it made comes back. Watch the answers travel up the tree.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def total(node):
    if node is None:
        return 0
    left = total(node.left)
    right = total(node.right)
    return left + right + node.val  #? left + right + node.val

root = TreeNode(6, TreeNode(3, TreeNode(8), TreeNode(1)),
                TreeNode(4))
print(total(root))
```

There were 11 calls for 5 nodes: one for each node, and one for each of the 6 links that are `None`. No call
looked further than its own node: the call on 3 never saw the 6 above it, and it got the 8 and the 1 as finished
answers.
:::

Now do the bookkeeping yourself, without the program.

::: hand show=root,finished
A recursive function is called on the root of this tree. A call on a node first calls the function on the left
child and waits for it, then calls it on the right child and waits for it, and only then finishes. A call on a
missing child finishes at once. Click the nodes in the order in which their calls **finish**. Press Done when
every call has finished.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(3, TreeNode(8, None, TreeNode(5)), TreeNode(1, TreeNode(7), TreeNode(4)))
finished = []

def count(node):
    if node is None:
        return 0
    left = count(node.left)
    right = count(node.right)
    finished.append(node.val)  #! pick node
    return left + right + 1

count(root)
```

The call on 3 started first and finished last: it had to wait for everything below it. Every node finished after
all the nodes of its two subtrees. That is why the combine step may use the two answers: they are complete by
the time it runs.
:::

## When the empty tree has no obvious answer

For `count` and `total` the empty tree answered 0. What is the largest value of an empty tree? It has none. The
way out is to return a value that can never win: `float("-inf")`, minus infinity, which is smaller than every
number.

```python
def largest(node):
    if node is None:                      # 1. empty tree: a value that never wins
        return float("-inf")
    left = largest(node.left)             # 2. ask both subtrees
    right = largest(node.right)
    return max(left, right, node.val)     # 3. combine with the node itself
```

The rule behind that choice: **the answer for the empty tree must leave the combine step unchanged.** Adding 0
changes no sum. Taking `max` with minus infinity changes no maximum. The same rule gives 1 for a product of all
the values and plus infinity for the smallest value.

::: quiz
Every node of a binary tree has the fields `val`, `left` and `right`, and an empty tree is `None`.
`all_even(node)` must return `True` when every value in the tree is even. Which value belongs in the place of
`EMPTY`?

```python
def all_even(node):
    if node is None:
        return EMPTY
    return all_even(node.left) and all_even(node.right) and node.val % 2 == 0
```

- [ ] `False`, because an empty tree holds no even value :: Follow a leaf that holds 4: its two subtrees are empty and would both answer `False`, so `and` makes the leaf answer `False` too. Every tree would fail.
- [x] `True`, because an empty tree holds no odd value :: Yes. An empty tree holds no value that breaks the rule, and `True and x` is `x`: the answer of an empty subtree leaves the combine step unchanged.
- [ ] `0`, as in a function that counts :: In a test 0 counts as false, and `0 and ...` gives 0. A leaf would hand 0 up to its parent, and no tree could ever answer `True`.
- [ ] `None`, because there is nothing to check :: `None and ...` gives `None`, which counts as false. The leaves would pass `None` upwards and the root would return `None` for every tree.
:::

## A yes-or-no answer can stop early

*Is the value `x` somewhere in the tree?* The empty tree answers `False`. A node that holds `x` can answer
`True` at once, without asking anybody. Otherwise `x` is in the tree when it is in the left subtree **or** in the
right one.

```python
def contains(node, x):
    if node is None:              # 1. empty tree: x is not in it
        return False
    if node.val == x:             # the node itself can answer at once
        return True
    return contains(node.left, x) or contains(node.right, x)    # 2. ask, 3. combine
```

`or` stops as soon as its left side is true, so the right subtree is not searched when the left one has found
`x`. The answer travels straight up through the waiting calls.

::: predict
This version of `contains` also notes every node it looks at. What does the program print?

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

seen = []

def contains(node, x):
    if node is None:
        return False
    seen.append(node.val)
    if node.val == x:
        return True
    return contains(node.left, x) or contains(node.right, x)

root = TreeNode(5, TreeNode(9, TreeNode(4), TreeNode(7)), TreeNode(2, None, TreeNode(6)))
print(contains(root, 7), seen)
```

The search goes left first, as deep as it can: 5, then 9, then 4. Both subtrees of 4 are empty and answer
`False`, so the call on 9 asks its right subtree, where 7 is found. Back in the call on 5, the left side of
`or` is now `True`, so the right subtree is never asked: 2 and 6 are not in the list. A value that is not in the
tree makes the function look at every node.
:::

## What it costs

**Time.** Every node gets exactly one call, and so does every link that is `None`. A tree with n nodes has n + 1
such links, so there are 2n + 1 calls, and each does a fixed amount of work of its own: **O(n)**.

**Space.** A reminder from the recursion lesson: every call that has started and not yet finished keeps its
variables in memory. The calls that wait at one moment are the calls on the nodes between the root and the node
that is running. There are never more of them than the height of the tree plus two. So the extra memory is
**O(height)**, and the height depends on the shape:

```text
bushy: 7 nodes, height 2             a path: 7 nodes, height 6

          4                          1
        /   \                         \
       2     6                         2
      / \   / \                         \
     1   3 5   7                         3
                                          \
                                           4      and so on, down to 7
```

| nodes | height of the bushiest tree | height of a path |
|---|---|---|
| 7 | 2 | 6 |
| 1 000 | 9 | 999 |
| 1 000 000 | 19 | 999 999 |

In the bushiest tree every level is full before the next one starts, and each level has twice as many places as
the one above it. So its height is about log₂ n. A tree whose height stays close to log₂ n is called
**balanced**. Say the cost in an interview like this: "O(n) time, and O(h) space for the recursion, where h is
the height: O(log n) if the tree is balanced, O(n) if it is one long path."

A long path is a real limit in Python, which stops a recursion that is about 1000 calls deep. Run this, then
change `5000` to `500` and run it again.

```python run
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def count(node):
    if node is None:
        return 0
    return count(node.left) + count(node.right) + 1

root = None
for v in range(5000):             # a path: each new node gets the tree so far as its left child
    root = TreeNode(v, root)

try:
    print(count(root))
except RecursionError:
    print("RecursionError: too many calls were waiting at the same time")
```

::: quiz
A recursive function visits every node of a binary tree with n nodes once and does a fixed amount of work at
each. It builds no list and no dict. How much extra memory does it need?

- [ ] O(1), because it stores nothing :: The calls that wait are memory too. Each one keeps its own variables until the calls it made have come back.
- [ ] O(log n), because a tree with n nodes has about log n levels :: That holds for a bushy tree only. Nothing forces a tree to be bushy: think of one in which every node has a single child.
- [ ] O(n) for every tree, because it makes about 2n calls :: The calls are not all alive together. When a call finishes, its memory is given back before the next subtree starts.
- [x] O(h), where h is the height of the tree :: Right. The waiting calls are the ones on the way from the root to the running node, so their number follows the height: about log n for a bushy tree, n for a path.
:::

## Three slips to know

**Forgetting the empty tree.** Without step 1 the recursion walks off the bottom of the tree: at a leaf it calls
itself on `None`, and that call reads `None.left`. The `AttributeError` from the first run block is the result.

**Reading through a link that may be `None`.** A test such as `node.left.val > node.val` raises at every node
without a left child. Check the link first, in the same test:

```python
def left_child_is_larger(node):
    return node.left is not None and node.left.val > node.val
```

`and` stops at its first false part, so `node.left.val` is read only when there is a left child.

**Returning nothing from one branch.** A function that reaches its end without a `return` hands back `None`.
One level up, that `None` either raises a `TypeError` in an addition or, worse, passes for an answer.

::: quiz
Every node of a binary tree is an object with the fields `val`, `left` and `right`, and a missing child is
`None`. This function is meant to return the sum of all the values. What does `total(root)` give when `root`
holds 5 and has two children that are leaves, 3 and 8?

```python
def total(node):
    if node is None:
        return 0
    if node.left is None and node.right is None:
        return node.val
    total(node.left) + total(node.right) + node.val
```

- [ ] `16` :: The last line does work out 3 + 8 + 5. Look at what happens to that number afterwards.
- [x] `None` :: Right. The last line computes 16 and throws it away, because it has no `return`. A function that reaches its end returns `None`.
- [ ] It raises a `TypeError` :: That is what a taller tree would do: a call would get `None` back from a child that is not a leaf and try to add to it. Here both children are leaves and return numbers, so the addition works. Then ask what the call on the root hands back.
:::

::: note Coming from Java or C++
`None` is the null pointer, and `node.left` is `node->left`. There is no `new` and no `delete`: a node that no
name and no link refers to any more is freed for you. The limit on the depth of recursion is much lower than you
are used to: about 1000 calls by default. For a tree that may be a long path, an interviewer expects you to
mention it and to know that a walk can be written with a loop and a stack of your own, which the next lesson
shows.
:::

## Your turn

::: arrange
Build a function that counts the leaves of a tree. The first three lines define the class, in a shorter form
that sets all three fields on one line. A leaf is a second base case: it answers 1 without asking anybody.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def leaves(node):
    if node is None:
        return 0
    if node.left is None and node.right is None:
        return 1
    return leaves(node.left) + leaves(node.right)

print(leaves(TreeNode(5, TreeNode(9, TreeNode(4), TreeNode(7)), TreeNode(2))))
```
:::

::: exercise ltree01 complete
The three steps are marked. Fill in the answer for the empty tree and the combine step, which has to decide
something about the node itself.
:::

::: exercise ltree02 write
Now all three steps on your own, with a yes-or-no answer. Decide first what the empty tree answers, and be
careful with links that are `None`.
:::

::: explain
A function `largest(node)` returns the largest value in a binary tree by taking the `max` of the node's value
and the answers of its two subtrees. Why is it wrong to let it return 0 for an empty tree? Give a tree for which
that goes wrong, and say what the empty tree should answer.
---
Every leaf asks two empty subtrees, so the answer of the empty tree takes part in every `max`. With 0, a tree
whose values are all negative, for example a single node holding -3, returns 0, a value that is not in the tree.
The empty tree must answer with something that leaves the combine step unchanged: for `max` that is minus
infinity, `float("-inf")`.
:::

## How to recognise it

Reach for the three steps when a problem hands you the root of a tree and wants one answer about the whole
tree: a count, a sum, a largest or smallest value, a yes or a no. The test is one question: "if I already had
the answer for the left subtree and for the right subtree, could I work out the answer for this node?" If so,
write the base case, ask both subtrees, and combine.

The three steps alone are not enough when the nodes must come out in a particular order, for example level by
level. The next lesson is about the orders in which a tree can be walked.

Next, use it under the clock in the gym: alg37 asks for a height, counted in nodes, alg38 changes the tree while
the recursion runs over it, and alg86 runs one recursion over two trees side by side.
