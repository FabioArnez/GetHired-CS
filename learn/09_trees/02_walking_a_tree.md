+++
id = "tree2"
title = "Walking a tree: depth first in three orders, and level by level"
minutes = 45
tier = "core"
requires = ["tree1", "pyds4"]
leads_to = ["alg40", "alg41", "alg46", "alg45"]
summary = "Walk a tree in pre-order, in-order, post-order or level by level, and pick the walk a problem needs."
+++

**After this lesson you can** write down the pre-order, the in-order and the post-order of a tree, by hand and
in code, walk a tree level by level with a queue, and choose the walk that a problem needs.

## Start with a guess

Try the question below before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
The function below visits every node of the tree and appends its value to a list. Work out what the program
prints.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def walk(node, out):
    if node is None:
        return
    out.append(node.val)
    walk(node.left, out)
    walk(node.right, out)

root = TreeNode(6, TreeNode(2, TreeNode(9), TreeNode(4)), TreeNode(7))
out = []
walk(root, out)
print(out)
```

The function appends the value of a node and then walks the whole left subtree before it touches the right one.
So after 6 comes 2, then everything below 2 (9, then 4), and only then 7. If you answered `[6, 2, 7, 9, 4]`,
you went through the tree level by level. That is a walk too, with different code, and it is the second half of
this lesson.
:::

## Depth first: three orders, one difference

A **walk** of a tree (also called a **traversal**) visits every node exactly once. The recursion of the last
lesson is a walk: it goes down into the left subtree as deep as it can, comes back, and then does the same on
the right. That is called **depth first**.

A depth-first walk does three things at a node: it walks the left subtree, it walks the right subtree, and it
**handles the node itself**, which means whatever the walk is for: print the value, append it to a list, add it
to a total. The left subtree always comes before the right one. The only choice is when the node itself is
handled, and each choice has a name:

| order | the node itself is handled | in short |
|---|---|---|
| **pre-order** | before its two subtrees | node, left, right |
| **in-order** | between its two subtrees | left, node, right |
| **post-order** | after its two subtrees | left, right, node |

On the smallest tree that shows the difference:

```text
      2
     / \           pre-order: 2 1 3       in-order: 1 2 3       post-order: 1 3 2
    1   3
```

On a larger tree the same rule applies at every node. To do it by hand, treat each subtree as one block first,
and open the blocks afterwards:

```text
          6
        /   \
       2     7
      / \     \
     9   4     5
```

| order | the three parts at the root | with the blocks opened |
|---|---|---|
| pre-order | 6, (subtree of 2), (subtree of 7) | 6, 2, 9, 4, 7, 5 |
| in-order | (subtree of 2), 6, (subtree of 7) | 9, 2, 4, 6, 7, 5 |
| post-order | (subtree of 2), (subtree of 7), 6 | 9, 4, 2, 5, 7, 6 |

Look at the subtree of 7 in the in-order row. 7 has no left subtree, so nothing comes before it: 7, then 5. A
missing subtree takes no step.

Now do one of each yourself.

::: hand show=root,order
Walk this tree in **pre-order**: at every node, first the node itself, then its whole left subtree, then its
whole right subtree. Click the nodes in the order in which they are handled, starting with the root. Press Done
when every node has been handled.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(4, TreeNode(8, TreeNode(1)), TreeNode(3, TreeNode(6), TreeNode(2)))
order = []

def walk(node):
    if node is None:
        return
    order.append(node.val)  #! pick node
    walk(node.left)
    walk(node.right)

walk(root)
```

In pre-order every node comes before everything below it, so the root is first. The 3 had to wait until the
whole subtree of 8 was finished.
:::

::: hand show=root,order
Walk this tree **in-order**: at every node, first its whole left subtree, then the node itself, then its whole
right subtree. A missing subtree takes no step. Click the nodes in the order in which they are handled. Press
Done when every node has been handled.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(5, TreeNode(2, None, TreeNode(9)), TreeNode(8, TreeNode(1), TreeNode(6)))
order = []

def walk(node):
    if node is None:
        return
    walk(node.left)
    order.append(node.val)  #! pick node
    walk(node.right)

walk(root)
```

The walk starts at the root but the root is not handled first: its left subtree comes before it. The first node
handled is the first one that has nothing on its left, here the 2. In the drawing, in-order reads the nodes from
left to right.
:::

::: hand show=root,order
Walk this tree in **post-order**: at every node, first its whole left subtree, then its whole right subtree,
then the node itself. Click the nodes in the order in which they are handled. Press Done when every node has
been handled.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(1, TreeNode(7, TreeNode(3)), TreeNode(4, None, TreeNode(9)))
order = []

def walk(node):
    if node is None:
        return
    walk(node.left)
    walk(node.right)
    order.append(node.val)  #! pick node

walk(root)
```

In post-order every node comes after everything below it, so the root is last. It is the order in which the
calls of a recursion finish, which you clicked in the last lesson.
:::

## The code: one line moves

The three walks are one function with one line in three places. `out` is the caller's list: every call appends
to that one list, because a parameter is one more name for the caller's object (the lesson on names and
objects, run1).

```python
def pre_order(node, out):
    if node is None:
        return
    out.append(node.val)             # the node itself: before
    pre_order(node.left, out)
    pre_order(node.right, out)

def in_order(node, out):
    if node is None:
        return
    in_order(node.left, out)
    out.append(node.val)             # the node itself: between
    in_order(node.right, out)

def post_order(node, out):
    if node is None:
        return
    post_order(node.left, out)
    post_order(node.right, out)
    out.append(node.val)             # the node itself: after
```

Each walk makes one call per node and one per empty link: O(n) time. The waiting calls take O(height) memory, as
in the last lesson, and the list takes O(n).

## Which order for which job

**Pre-order: a node before everything below it.** Use it when a node must be handled before its subtrees:
printing a tree as an outline, copying a tree (make the node, then its children), writing a tree to a file from
which it can be rebuilt from the top. The outline below also shows a second habit: a call can hand information
**down** to the calls it makes. Here it is the depth, one more for each level. Run it, then move the `print`
line below the two calls and see every node come after its subtrees.

```python run
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def outline(node, depth):
    if node is None:
        return
    print("    " * depth + str(node.val))    # the node itself first
    outline(node.left, depth + 1)             # a child is one level deeper
    outline(node.right, depth + 1)

root = TreeNode(6, TreeNode(2, TreeNode(9), TreeNode(4)), TreeNode(7, None, TreeNode(5)))
outline(root, 0)
```

**Post-order: the children's answers first.** Whenever a node needs the results of its subtrees, it must be
handled after them. That is the three-step recursion of the last lesson: `count`, `total` and `largest` are
post-order walks in which "handle the node" is the combine step. Another example is a tree that stands for a
calculation, with numbers in the leaves and an operation in every other node:

```text
        *
       / \
      +   4          stands for (2 + 3) * 4
     / \
    2   3
```

The `*` cannot be worked out before the `+` below it. The shape of the tree says what is computed first, so the
tree needs no brackets.

::: predict
In this tree a leaf holds a number, and every other node holds `"+"` or `"*"` and has two children. What does
the program print?

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def value(node):
    if node.left is None and node.right is None:
        return node.val
    a = value(node.left)
    b = value(node.right)
    if node.val == "+":
        return a + b
    return a * b

tree = TreeNode("+", TreeNode(2), TreeNode("*", TreeNode(3), TreeNode(4)))
print(value(tree))
```

The root is the `+`. Its left subtree is the leaf 2 and its right subtree is the `*` with the leaves 3 and 4. A
node is worked out after its two subtrees: first 3 * 4 = 12, then 2 + 12 = 14. If you answered 20, you computed
(2 + 3) * 4, which is a different tree, with `*` at the root.
:::

**In-order: from left to right.** In-order handles everything to the left of a node before the node, and
everything to its right after it. For most trees that is not an order anybody needs. It becomes the most useful
of the three in the next lesson, where the place of a value in the tree depends on its size.

::: quiz
Every node of a binary tree stands for a folder and stores the size of the files that lie directly in it. A
program must print, for every folder, its total size: its own files plus the totals of the folders below it.
Each total should be computed once. In which order must the nodes be handled?

- [ ] Pre-order: the node before its subtrees :: When a node is handled first, the totals of the folders below it do not exist yet. It would have to walk its subtrees again to add them up.
- [ ] In-order: the node between its subtrees :: At that moment the total of the left subtree is known and the total of the right subtree is not. The node needs both.
- [x] Post-order: the node after its subtrees :: Right. A folder's total needs the totals of both subtrees, so the folder is handled once both are finished. It is the combine step of the recursion.
:::

## Breadth first: level by level, with a queue

The tempting wrong answer to the opening question was 6, 2, 7, 9, 4: the nodes from the top down, each level
from left to right. That walk is called **breadth first**, or level order.

Recursion does not give this order. A call on a node goes all the way down into that node's subtree and comes
back when the subtree is finished. Breadth first has to leave a subtree after one node and come back to it
later. So it needs a place for the nodes that have been found and not yet handled, and it must handle them in
the order in which they were found. First found, first handled: that is a queue.

A reminder from the lesson on stacks and queues (pyds4): a `collections.deque` is Python's queue. `append(x)`
adds at the back and `popleft()` removes from the front, both in O(1). A list would need `pop(0)`, which is
O(n).

1. **Put the root in the queue.**
2. **Take a node from the front** and handle it.
3. **Add its children at the back**, the left one first.
4. **Repeat until the queue is empty.**

```python
from collections import deque

def breadth_first(root):
    out = []
    if root is None:
        return out
    queue = deque([root])                  # 1. put the root in the queue
    while queue:                           # 4. repeat until the queue is empty
        node = queue.popleft()             # 2. take a node from the front
        out.append(node.val)               #    and handle it
        if node.left is not None:          # 3. add its children at the back
            queue.append(node.left)
        if node.right is not None:
            queue.append(node.right)
    return out
```

On the six-node tree drawn above, one row per round:

| node taken | children added | queue afterwards (front on the left) | `out` |
|---|---|---|---|
| 6 | 2, 7 | 2 7 | 6 |
| 2 | 9, 4 | 7 9 4 | 6 2 |
| 7 | 5 | 9 4 5 | 6 2 7 |
| 9 | | 4 5 | 6 2 7 9 |
| 4 | | 5 | 6 2 7 9 4 |
| 5 | | empty | 6 2 7 9 4 5 |

Why do the nodes come out in order of depth? The children of a node are one level deeper than the node, and they
join at the back, behind every node that was already waiting. So all the nodes of one depth leave the queue
before the first node of the next depth does.

Step through it on another tree. A queue of nodes is drawn with the nodes' values in its cells.

::: trace queue=queue
The node at the front is the next to be handled. Three times the view asks which node that is.

```python
from collections import deque

class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(4, TreeNode(8, TreeNode(1), TreeNode(6)),
                TreeNode(3, None, TreeNode(2)))
out = []
queue = deque([root])
while queue:
    node = queue.popleft()  #? node.val
    out.append(node.val)
    if node.left is not None:
        queue.append(node.left)
    if node.right is not None:
        queue.append(node.right)
print(out)
```

After 8 came 3, not the children of 8: they had joined the queue behind 3. The queue held nodes of at most two
depths at any moment: the rest of one level at the front, and the start of the next level behind it.
:::

### Carrying the depth along

Breadth first hands you the nodes in order of depth, but a node does not know its own depth. When a problem
needs it, put it in the queue together with the node: the queue then holds pairs `(node, depth)`. The root goes
in with depth 0, and a child goes in with the depth of its parent plus 1. Taking a pair out with
`node, depth = queue.popleft()` gives each half its own name.

A worked example. *How far from the root is the nearest leaf? Return the smallest depth at which a leaf occurs.
The tree is not empty.*

```python
from collections import deque

def nearest_leaf_depth(root):
    queue = deque([(root, 0)])                        # the root has depth 0
    while queue:
        node, depth = queue.popleft()                 # take a pair from the front
        if node.left is None and node.right is None:
            return depth                              # the first leaf to come out is a nearest one
        if node.left is not None:
            queue.append((node.left, depth + 1))      # a child is one deeper than its parent
        if node.right is not None:
            queue.append((node.right, depth + 1))
```

The nodes leave the queue in order of depth, so no leaf that comes out later can be nearer than the first one.
The function stops there and never looks at the deeper part of the tree. A depth-first walk has no such luck:
the first leaf it reaches may be the deepest of all, so it has to go on.

::: predict
This loop looks like a breadth-first walk, but `waiting` is a plain list and `pop()` takes its **last** item.
Trace it with the list on paper. What does the program print?

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(6, TreeNode(2, TreeNode(9), TreeNode(4)), TreeNode(7, None, TreeNode(5)))
waiting = [root]
out = []
while waiting:
    node = waiting.pop()
    out.append(node.val)
    if node.left is not None:
        waiting.append(node.left)
    if node.right is not None:
        waiting.append(node.right)
print(out)
```

A list that is popped at its end is a stack: the newest node leaves first. After 6, the list holds 2 and 7, and
7 is taken. Its child 5 goes on top and is taken next, so the whole subtree of 7 is finished before 2 gets its
turn: the walk has become depth first. Then 2 is taken, 9 and 4 are pushed, and 4 leaves before 9. One change,
from the oldest waiting node to the newest, turns breadth first into depth first. This loop is also how to walk
depth first without recursion, when a tree is too deep for the limit on waiting calls.
:::

## What the walks cost

Every walk handles each node once: **O(n) time** for all four. They differ in the memory for what is waiting.

- **Depth first** keeps the calls that wait, one for each node on the way from the root to the current node:
  **O(height)**.
- **Breadth first** keeps a queue that can hold a whole level: **O(width)**, where the width is the number of
  nodes on the fullest level.

| shape, n nodes | depth first: waiting calls | breadth first: longest queue |
|---|---|---|
| bushy (every level full) | about log₂ n | about n / 2 |
| a path | n | 1 |

In a tree whose levels are all full, the lowest level holds about half of all the nodes, and at the moment the
walk reaches that level, all of it sits in the queue.

::: quiz
A binary tree has about a million nodes, and all of its 20 levels are full. A program must add up all the values
and may use either walk. Which statement about the extra memory is right?

- [ ] Breadth first needs less: a queue holds one level, and a level is small :: The levels double on the way down. Work out how many nodes the lowest of 20 full levels holds.
- [x] Depth first needs less: its waiting calls follow the height :: Right. The height is 19 here, so about 20 calls wait. The queue has to hold the whole lowest level at one moment: about 500 000 nodes, half of the tree.
- [ ] They need the same, because both visit every node once :: That is their time. The memory is what waits at one moment: a path of calls in one walk, a level of nodes in the other.
- [ ] Breadth first needs less: it uses a loop, and a loop needs no memory :: The loop is cheap, but the queue it works on is memory, and it holds every node that has been found and not yet handled.
:::

::: note Coming from Java or C++
`collections.deque` plays the part of `ArrayDeque` or `std::queue`. `node, depth = queue.popleft()` unpacks a
pair in one line, where you would write a small struct or `std::pair`. The recursive walks are the ones you
know, but remember Python's limit of about 1000 waiting calls: for a tree that may be one long path, use the
loop with a stack of your own, or breadth first.
:::

## Your turn

::: arrange
Build a walk that prints the nodes from right to left: at every node, first the whole right subtree, then the
node itself, then the whole left subtree. It is in-order seen in a mirror. The first three lines define the
class, in a shorter form that sets all three fields on one line.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def right_to_left(node):
    if node is None:
        return
    right_to_left(node.right)
    print(node.val)
    right_to_left(node.left)

right_to_left(TreeNode(6, TreeNode(2, TreeNode(9), TreeNode(4)), TreeNode(7)))
```
:::

::: exercise ltree03 complete
A breadth-first walk with `(node, depth)` pairs. The loop is given. Fill in the line that takes a pair from the
queue and the lines that add the children.
:::

::: exercise ltree04 write
Now a whole walk on your own. Decide first which walk hands you the nodes in an order that makes the question
easy, and what each waiting node has to carry with it.
:::

::: explain
A breadth-first walk keeps the nodes that wait in a queue and always takes the one that has waited longest. Why
does that rule make the nodes come out level by level? And what happens to the walk if it takes the newest
waiting node every time?
---
The children of a node are one level deeper than the node, and they are added behind everything that is already
waiting. So every node of one depth leaves the queue before any node of the next depth, and the walk goes level
by level. If the newest node is taken, a child is handled straight after its parent, before the parent's
neighbours on the same level: the walk dives down one subtree first, which is depth first.
:::

## How to recognise it

Ask what must be known, or done, before a node can be handled.

- A node must come **before** what is below it (an outline, a copy, a tree written out so that it can be
  rebuilt): pre-order.
- A node needs the **results** of its subtrees (a size, a sum, the value of a calculation): post-order, which is
  the three steps of the last lesson.
- The words "level", "row", "depth", "nearest to the root" or "as seen from one side": breadth first with a
  queue, with the depth in the queue next to the node when the answer needs it.

Not every tree problem needs a walk of the whole tree. When one comparison at a node can tell you which of its
two subtrees holds the answer, you follow a single path down. That is the next lesson.

Next, use the walks in the gym: alg40 groups the breadth-first order into levels, alg41 and alg45 need to know
where each node sits (its depth, its column), and alg46 writes a tree out and reads it back.
