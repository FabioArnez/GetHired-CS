+++
id = "tree3"
title = "Binary search trees: the order is in the shape"
minutes = 45
tier = "core"
requires = ["tree2", "bs1"]
leads_to = ["alg42", "alg44", "alg43"]
summary = "Search and insert in a binary search tree along one path, and read its values in sorted order."
+++

**After this lesson you can** search and insert in a binary search tree, say what each costs and when that cost
gets worse, and use the fact that an in-order walk of such a tree gives its values in sorted order.

## Start with a guess

Try the question below before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
The loop below starts at the root and moves down one link per round. Work out what the program prints.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def looked_at(root, x):
    seen = []
    node = root
    while node is not None and node.val != x:
        seen.append(node.val)
        if x < node.val:
            node = node.left
        else:
            node = node.right
    return seen

root = TreeNode(8, TreeNode(3, TreeNode(1), TreeNode(6)), TreeNode(10, None, TreeNode(14)))
print(looked_at(root, 6), looked_at(root, 9))
```

For 6: it is smaller than 8, so the loop goes left; it is larger than 3, so the loop goes right, and there is
the 6. For 9: it is larger than 8, so right; it is smaller than 10, so left, and there is nothing: `None`. The
loop never goes back up and never looks at the other side. After two nodes it has given up on 9, in a tree of
six. Whether that is safe depends on how the values are arranged, and that arrangement is the subject of this
lesson.
:::

## The rule: smaller on the left, larger on the right

In the last two lessons a value could sit anywhere in a tree, so finding one meant looking at every node: O(n).
A sorted list does better. A reminder from the lesson on binary search (bs1): look at the middle of a sorted
range, and half of the range can be thrown away. But a sorted list is expensive to add to, because inserting
into the middle of a list moves everything behind the new item: O(n).

A **binary search tree**, BST for short, keeps values in order through its shape, so that a search and an insert
both follow one path down from the root.

**The rule: for every node, every value in its left subtree is smaller than the node's value, and every value in
its right subtree is larger.**

In this lesson all the values of a tree are different.

```text
            8
          /   \
         3     10
        / \      \
       1   6      14
          / \
         4   7
```

Check it at 8: the left subtree holds 3, 1, 6, 4 and 7, all smaller, and the right subtree holds 10 and 14, both
larger. Check it at 3: on the left 1, on the right 6, 4 and 7. It holds at every node.

The rule speaks about whole subtrees, not only about children. The difference matters:

```text
            8
          /   \
         3     10
        / \
       1   9
```

Every node of this tree is larger than its left child and smaller than its right child: 3 < 8 < 10, and
1 < 3 < 9. The tree still breaks the rule at the root, because 9 sits in the left subtree of 8 and is not
smaller than 8. The damage is real: a search for 9 compares it with 8, goes right, and never finds it.

::: quiz
In a binary search tree, for every node, all values in its left subtree are smaller than the node's value and
all values in its right subtree are larger. Which of these three trees are binary search trees?

```text
   A:      6            B:    2            C:      5
         /   \                 \                 /   \
        2     9                 9               3     8
       / \                     /               / \
      1   7                   4               1   4
                               \
                                7
```

- [ ] All three :: In A every child is on the correct side of its own parent. Now check the root against its whole left subtree: which values hang below the 2?
- [ ] Only C :: C is one. B looks odd, but a search tree does not have to be bushy. Check each node of B against the rule: is anything in a wrong subtree?
- [x] B and C :: Right. In A the 7 sits in the left subtree of 6 although it is larger than 6. B is a thin tree, but every value is on the correct side of every node above it.
- [ ] A and C :: Find the 7 in A: on which side of the root does it sit, and on which side does a value larger than 6 belong? Then check B node by node before you rule it out.
:::

## Search: one comparison per level

The rule makes one comparison enough to throw away a whole subtree.

1. **Start at the root.**
2. **Compare** `x` with the value of the node. If they are equal, `x` is found.
3. **Go one way.** If `x` is smaller, go to the left child, otherwise to the right child. The other subtree
   cannot hold `x`, so it is dropped without a look.
4. **Stop at `None`.** If the link you want to follow is empty, `x` is not in the tree.

```python
def contains(root, x):
    node = root                      # 1. start at the root
    while node is not None:          # 4. stop at None
        if x == node.val:            # 2. compare
            return True
        if x < node.val:             # 3. go one way
            node = node.left
        else:
            node = node.right
    return False
```

This is binary search with links in place of positions. The node plays the part of the middle of the range, its
left subtree is the lower part and its right subtree is the upper part. There is no recursion, because there is
nothing to come back to: the function never needs the other subtree. `node = node.left` moves a name down the
tree and changes no node, as a walk along a linked list does.

Searching the first tree of this lesson for 7:

| node | comparison | what happens |
|---|---|---|
| 8 | 7 < 8 | go left; 10 and 14 are dropped |
| 3 | 7 > 3 | go right; 1 is dropped |
| 6 | 7 > 6 | go right; 4 is dropped |
| 7 | 7 == 7 | found |

Four comparisons in a tree of eight nodes: one per level.

::: hand show=root,path
This is a binary search tree: at every node, the smaller values are in its left subtree and the larger ones in
its right subtree. Search it for the value **13**, which may or may not be in the tree. Start at the root. At
each node compare 13 with the node's value and follow the link to the side where 13 would have to be. Click every
node that the search compares with, in order. Press Done when the search has ended: either it has found 13, or
the link it wants to follow is empty.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(9, TreeNode(4, TreeNode(2), TreeNode(6)), TreeNode(15, TreeNode(12), TreeNode(20)))
x = 13
path = []
node = root
while node is not None:
    path.append(node.val)  #! pick node
    if x == node.val:
        break
    if x < node.val:
        node = node.left
    else:
        node = node.right
```

Three comparisons, and the search knows that 13 is not among the seven values: it would have to be the right
child of 12, and that place is empty. Four of the seven nodes were never looked at.
:::

## Insert: search until you fall off, attach there

To add a value, search for it. The search ends at an empty link, and that link is the one place where the new
value can hang without breaking the rule: every comparison on the way down has sent it to the correct side of a
node above it.

1. **Walk down as in a search**, and remember the last node you stood on.
2. **Attach the new node** to that node: on its left if the new value is smaller, on its right if it is larger.

```python
def insert(root, x):
    if root is None:                 # an empty tree: the new node is the root
        return TreeNode(x)
    node = root
    while node is not None:          # 1. walk down as in a search
        parent = node                #    and remember the last node you stood on
        if x < node.val:
            node = node.left
        else:
            node = node.right
    if x < parent.val:               # 2. attach the new node where the walk fell off
        parent.left = TreeNode(x)
    else:
        parent.right = TreeNode(x)
    return root
```

The function returns the root, so that the caller can write `root = insert(root, x)` for an empty tree too. A
new value always becomes a leaf, and no other node moves. Step through two inserts. The view asks which way the
walk turns.

::: trace
Each round of the loop makes one comparison and moves `node` down one link. `parent` follows one step behind,
and it is where the new node is attached when `node` runs off the tree.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def insert(root, x):
    if root is None:
        return TreeNode(x)
    node = root
    while node is not None:
        parent = node
        if x < node.val:  #? x < node.val
            node = node.left
        else:
            node = node.right
    if x < parent.val:
        parent.left = TreeNode(x)
    else:
        parent.right = TreeNode(x)
    return root

root = TreeNode(8, TreeNode(3, TreeNode(1)), TreeNode(10))
root = insert(root, 6)
root = insert(root, 9)
```

6 went left at 8 and right at 3, where the walk fell off: it became the right child of 3. 9 went right at 8 and
left at 10. Neither insert looked at more than two nodes, and neither moved a node that was already there.
:::

::: hand show=root,todo
The tree holds one value, 8, and it is a binary search tree: at every node, smaller values go into the left
subtree and larger ones into the right subtree. The values in `todo` are inserted one at a time, the first cell
first. To insert a value, start at the root and go left or right by comparing, until the link you want to follow
is empty: the new node is attached there. For each value of `todo`, click the node that becomes the **parent**
of the new node. Press Done when `todo` is empty.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(8)
todo = [3, 12, 5, 10, 1, 14]
while todo:
    x = todo[0]
    node = root
    while node is not None:
        parent = node
        if x < node.val:
            node = node.left
        else:
            node = node.right
    del todo[0]  #! pick parent
    if x < parent.val:
        parent.left = TreeNode(x)
    else:
        parent.right = TreeNode(x)
```

The 5 is smaller than 8 and larger than 3, so its only possible place was the right side of 3. The shape of the
tree was decided by the order of arrival: 8 came first and stayed the root.
:::

## What it costs: the height again

A search and an insert both make one comparison per level, so both cost **O(height)**. For a bushy tree that is
about log₂ n, as for binary search in a sorted list: 20 comparisons for a million values.

But nothing in `insert` keeps the tree bushy. The shape depends on the order in which the values arrive. Insert
1, 2, 3, 4, 5 in that order and each new value is larger than everything before it, so it goes to the far right:

```text
1
 \
  2
   \
    3
     \
      4
       \
        5
```

This is a linked list with an unused left link in every node. Its height is n - 1, and a search in it is O(n).

Run this. It builds two trees from the same 1000 values and reports the largest number of comparisons that any
one insert needed. Then change `1000` to `2000`: one number doubles, the other hardly moves.

```python run
import random

class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def insert(root, x):
    """Insert x and return (root, the number of comparisons made on the way down)."""
    if root is None:
        return TreeNode(x), 0
    node, steps = root, 0
    while node is not None:
        parent = node
        steps += 1
        if x < node.val:
            node = node.left
        else:
            node = node.right
    if x < parent.val:
        parent.left = TreeNode(x)
    else:
        parent.right = TreeNode(x)
    return root, steps

def worst_insert(values):
    root, worst = None, 0
    for x in values:
        root, steps = insert(root, x)
        worst = max(worst, steps)
    return worst

values = list(range(1000))
print("values arrive in sorted order: ", worst_insert(values), "comparisons")
random.shuffle(values)
print("values arrive in random order: ", worst_insert(values), "comparisons")
```

Values that arrive in random order usually give a height that is a small multiple of log₂ n. Libraries do not
rely on luck: they use **self-balancing** search trees, such as red-black trees and AVL trees, which move a few
links after an insert so that the height never grows beyond about twice log₂ n, whatever the order of arrival.
Python has no search tree built in. When you need sorted data in Python, a sorted list with the `bisect` module
(the lesson on sorting and binary search), or a dict when you only look values up, usually does the job. In an
interview the tree is handed to you as a `TreeNode`, and you are asked to use its order, not to balance it.

::: quiz
The values 1, 2, 3, ..., 1000 are inserted in this order into an empty binary search tree, with a plain insert
that never rearranges anything. How many nodes does a search for 1000 compare with afterwards?

- [ ] About 10, because log₂ 1000 is about 10 :: That would be the height of a bushy tree. Draw the tree for 1, 2, 3, 4: where does each new value go, and what shape appears?
- [x] 1000, one for every value in the tree :: Right. Every new value is larger than all the earlier ones and becomes the right child of the last one. The tree is one path of 1000 nodes, and 1000 is at its end.
- [ ] About 500 :: That is the average over all 1000 values. This search is for the value that was inserted last, and it sits at the very end.
- [ ] 1: the largest value is always the right child of the root :: The largest value is at the end of the path of right links from the root. That path can be one link long or 999, depending on the shape.
:::

## In-order gives the values in sorted order

The in-order walk of the last lesson looked like the least useful of the three orders. Try it on a search tree
before you read on.

::: predict
Here is the in-order walk of the last lesson (left subtree, then the node, then the right subtree), run on a
binary search tree. What does the program print?

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def in_order(node, out):
    if node is None:
        return
    in_order(node.left, out)
    out.append(node.val)
    in_order(node.right, out)

root = TreeNode(8, TreeNode(3, TreeNode(1), TreeNode(6, TreeNode(4))),
                TreeNode(10, None, TreeNode(14)))
out = []
in_order(root, out)
print(out)
```

The values come out sorted, and that is no accident. In-order handles a node after its whole left subtree and
before its whole right subtree. In a search tree everything in the left subtree is smaller than the node, and
everything in the right subtree is larger. That is true at every node, so every value comes out after all the
smaller values and before all the larger ones.
:::

So a search tree hands over its values in sorted order in O(n), without any sorting. The two ends of that order
can be reached without a walk of the whole tree. The smallest value is the first in sorted order: start at the
root and follow left links until there is none. The largest is at the end of the right links. Both cost
O(height).

```python
def smallest(root):                  # the tree is not empty
    node = root
    while node.left is not None:
        node = node.left
    return node.val
```

## A walk that remembers a candidate

Often the value you ask about is not in the tree, and you want its nearest neighbour. *The floor of `x` is the
largest value in the tree that is not larger than `x`.* Walk down as in a search. A node whose value is at most
`x` is a candidate. Anything better than it must lie between the two, so it is larger than the node and can only
be in the right subtree. A node whose value is larger than `x` is no candidate, and neither is anything in its
right subtree.

```python
def floor(root, x):
    best = None                      # the best candidate so far
    node = root
    while node is not None:
        if node.val <= x:
            best = node.val          # a candidate; a better one can only be on the right
            node = node.right
        else:
            node = node.left         # too large, and so is its whole right subtree
    return best
```

The floor of 5 in the first tree of this lesson:

| node | comparison | `best` afterwards | go |
|---|---|---|---|
| 8 | 8 > 5 | none | left |
| 3 | 3 <= 5 | 3 | right |
| 6 | 6 > 5 | 3 | left |
| 4 | 4 <= 5 | 4 | right, which is empty |

The answer is 4. Each new candidate is larger than the one before, because a candidate is followed by a step to
the right, where everything is larger. So the last candidate is the best one, and one variable is enough. The
walk follows one path down: O(height) time and O(1) extra memory.

## Recursion that skips a subtree

The recursion of the first lesson of this module asks both subtrees, always. In a search tree the rule can tell
you that one of them has nothing to add, and then you do not ask it. *Count the values that are smaller than
`x`.*

```python
def count_smaller(node, x):
    if node is None:                         # empty tree
        return 0
    if node.val >= x:                        # the node and its whole right subtree are too large
        return count_smaller(node.left, x)
    return count_smaller(node.left, x) + 1 + count_smaller(node.right, x)
```

When the node's value is `x` or more, nothing in its right subtree can count, so that subtree is skipped whole,
however large it is. Only when the node itself counts are both subtrees asked. The calls visit the k values that
count and, besides them, only nodes on one path down the tree: O(height + k), where the recursion of the first
lesson would visit all n nodes.

::: quiz
A binary search tree holds a million values, and all of its 20 levels are full. Every node has the fields `val`,
`left` and `right`; smaller values are in a node's left subtree and larger ones in its right subtree.
`count_smaller(root, x)` is called with an `x` that is smaller than every value in the tree. About how many
calls does it make?

```python
def count_smaller(node, x):
    if node is None:
        return 0
    if node.val >= x:
        return count_smaller(node.left, x)
    return count_smaller(node.left, x) + 1 + count_smaller(node.right, x)
```

- [ ] About a million: a count has to look at every value :: Each call here skips a whole right subtree. Count how many nodes are left to visit when that happens at every level.
- [ ] 1: the root is too large, so the answer is 0 at once :: The root being too large rules out the root and its right subtree. The left subtree holds smaller values, and the function cannot know that they are all too large as well until it has gone down there.
- [ ] About two million: one call per node and one per empty link :: That is the cost of a recursion that asks both subtrees every time. Look at the second `if`: how many calls does a call make when the node is too large?
- [x] About 20: one call per level, down the left edge of the tree :: Right. Every node it meets is too large, so each call makes one further call, on the left child. The path ends at the bottom after about 20 nodes.
:::

::: note Coming from Java or C++
`TreeMap` and `TreeSet` in Java, and `std::map` and `std::set` in C++, are self-balancing search trees (red-black
trees in the usual implementations). Python's `dict` and `set` are hash tables: they find a key in O(1) on
average but keep no sorted order, so there is no `floorKey` or `lower_bound`. The closest tool in the standard
library is `bisect` on a sorted list: the search is O(log n), but an insert moves items and is O(n).
:::

## Your turn

::: arrange
Build a function that returns the depth at which the value `x` sits in a binary search tree (`x` is in the
tree). The line with `if ... else` in it picks one of two values: `a if test else b` is `a` when the test is
true, and `b` otherwise. The first three lines define the class, in a shorter form.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def depth_of(root, x):
    node, depth = root, 0
    while node.val != x:
        node = node.left if x < node.val else node.right
        depth += 1
    return depth

print(depth_of(TreeNode(8, TreeNode(3, TreeNode(1), TreeNode(6)), TreeNode(10)), 6))
```
:::

::: exercise ltree05 complete
The mirror image of the floor: a walk that remembers a candidate. The loop is given. Fill in what happens at a
node that is a candidate and at a node that is not.
:::

::: exercise ltree06 write
Now a recursion that uses the order to skip subtrees, on your own. Decide first what a node tells you when its
value lies below the range, inside it, or above it.
:::

::: explain
A binary search tree holds n values. A search in it may take about log₂ n comparisons, or about n. What decides
which of the two it is, and why can you not tell from n alone?
---
A search makes one comparison per level, so its cost is the height of the tree, and the height depends on the
shape, not only on n. The shape comes from the order in which the values were inserted: in a mixed order the
tree usually stays fairly bushy, with a height that is a small multiple of log₂ n, but values that arrive in
sorted order each hang below the last one and form a single path of height n - 1. Self-balancing trees
rearrange links after an insert to keep the height near log₂ n whatever the order.
:::

## How to recognise it

The statement says "binary search tree" or "BST", or it tells you that smaller values are on the left. Then ask
at every node: can one comparison rule out a whole subtree? If it can, follow one path, in O(height): a search,
an insert, the smallest or largest value, the nearest value below or above. If the answer needs many values,
remember that in-order gives them in sorted order, and that a recursion can skip the subtrees that lie outside
the range it cares about.

If the statement only says "binary tree", there is no order to use, and you are back to the walks of the last
two lessons. And say what the cost depends on: O(height) is O(log n) only if the tree is balanced.

Next, use it in the gym: alg42 asks you to check the rule, which speaks about whole subtrees, and alg44 is about
the sorted order. alg43 closes the group with a plain binary tree, without any order, and the three steps of the
first lesson of this module.
