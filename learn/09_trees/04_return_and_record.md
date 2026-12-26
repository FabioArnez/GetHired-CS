+++
id = "tree4"
title = "Return one thing, record another"
minutes = 40
tier = "core"
requires = ["tree1"]
leads_to = ["alg39"]
summary = "Solve tree problems in which the parent needs one number from each child and the answer is a different one."
+++

**After this lesson you can** solve a tree problem whose answer is measured at some node, anywhere in the tree:
you return to the parent what the parent needs, and record the best answer on the side.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
`total` adds up the values of a tree, and on the way it writes something down at every node. (`abs(x)` is `x`
without its sign.) Work out the two numbers this program prints.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

gaps = []

def total(node):
    if node is None:
        return 0
    left = total(node.left)
    right = total(node.right)
    gaps.append(abs(left - right))
    return left + right + node.val

root = TreeNode(3, TreeNode(4, TreeNode(9), TreeNode(2)), TreeNode(6, None, TreeNode(5)))
print(total(root), max(gaps))
```

The sum of all the values is 29. The list receives one number per node, the difference between the sums of its
two subtrees: 0 at each leaf, 9 - 2 = 7 at the node 4, 5 at the node 6 (nothing on its left, a 5 on its right),
and 15 - 11 = 4 at the root. The largest is 7. If you answered `29 4`, you looked at the root only. One walk
produced two results: the number that the calls hand to each other, and the numbers written down on the way.
:::

## A problem that three steps do not solve

A reminder from the first lesson on trees: a function over a tree has three steps. The empty tree has a known
answer, both subtrees are asked, and the two answers are combined with the node itself. The test for that method
was a question: "if I had the answer for the left subtree and for the right subtree, could I work out the answer
for this node?"

Now take this problem. *The **gap** at a node is the difference between the sum of the values in its left
subtree and the sum of the values in its right subtree, as a number without a sign. An empty subtree has the sum
0. What is the largest gap at any node of the tree?*

```text
              1             gap at 1:   |19 - 16| =  3
            /   \
           5     16         gap at 5:   |2 - 12|  = 10      the largest
          / \
         2   8              gap at 8:   |4 - 0|   =  4
            /
           4                the leaves 2, 4 and 16 have the gap 0
```

The answer is 10, and it is measured at the node 5, in the middle of the tree. Try the test question at the
root. Suppose you have the answers for its two subtrees: the largest gap on the left is 10, the largest gap on
the right is 0. What is the gap at the root? You cannot say. For that you need the two **sums**, 19 and 16, and
nobody handed them to you.

::: quiz
The gap at a node is the difference between the sum of its left subtree and the sum of its right subtree. This
function is meant to return the largest gap at any node of a binary tree (each node has `val`, `left` and
`right`, and a missing child is `None`). What does it return?

```python
def largest_gap(node):
    if node is None:
        return 0
    left = largest_gap(node.left)
    right = largest_gap(node.right)
    return max(left, right, abs(left - right))
```

- [ ] The largest gap, as it is meant to :: `abs(left - right)` is a gap only if `left` and `right` are sums. Read the two lines above it: what do the calls on the children return?
- [ ] The gap at the root, whatever happens further down :: `max` does look at the answers from below. Follow one leaf first: what does it return to its parent?
- [x] 0, for every tree :: Right. A leaf gets 0 and 0 and returns 0, so its parent gets zeros as well, and so on up to the root. No value of the tree is ever read. The parent needed sums and was handed gaps.
- [ ] The sum of all the gaps :: Nothing is added up here: `max` keeps one of its three arguments. Work out what a leaf returns, and then what its parent makes of it.
:::

## The slow repair: work out the sums again

The parent needs sums, so let every node fetch them with a separate function.

```python
def total(node):
    if node is None:
        return 0
    return total(node.left) + total(node.right) + node.val

def largest_gap_slow(node):
    if node is None:
        return 0
    here = abs(total(node.left) - total(node.right))
    return max(here, largest_gap_slow(node.left), largest_gap_slow(node.right))
```

This is correct, and it does the same work again and again. The root adds up everything below it. Then its child
adds up everything below itself, all of which the root has added up already. `total` visits a node once for
every node above it. In a bushy tree of a thousand nodes that is nine times at most. In a tree that is one long
path, it is up to n - 1 times:

| nodes | shape | nodes visited by `total` |
|---|---|---|
| 1 023 | bushy, every level full | 8 194 |
| 1 000 | one long path | 499 500 |
| 2 000 | one long path | 1 999 000 |

Twice as many nodes on a path, four times the work: O(n²).

Look at what is wasted. When `total` runs on the root, it passes through every node, and at that moment it holds
the sum of the node's left subtree and the sum of its right subtree. That is all a gap needs. One walk is
enough, if it looks at the gap while it passes.

## The idea: two jobs, kept apart

The function does two jobs at every node. Give each its own place, and never mix them.

1. **Empty tree.** Return what an empty subtree contributes to its parent.
2. **Ask both subtrees.** They return what this node needs.
3. **Record.** Measure the answer at this node, and compare it with the best one so far. The best one lives
   outside the recursion.
4. **Return what the parent needs.** This is not the answer to the problem.

Before you write any code, say two sentences: "the parent needs ..." and "at a node I measure ...". Here: the
parent needs the **sum** of the subtree, and at a node I measure the **gap**.

```python
def largest_gap(root):
    best = 0                              # the record, outside the recursion

    def total(node):                      # returns the sum of the subtree
        nonlocal best
        if node is None:                  # 1. empty tree
            return 0
        left = total(node.left)           # 2. ask both subtrees
        right = total(node.right)
        gap = abs(left - right)           # 3. record
        if gap > best:
            best = gap
        return left + right + node.val    # 4. return what the parent needs

    total(root)                           # the sum it returns is not used
    return best
```

`total` is defined inside `largest_gap`, and the line `nonlocal best` is new. A function that stands inside
another one can read the names of the function around it. Assigning is different: a name that a function assigns
to belongs to that function, and every call gets its own. `nonlocal best` asks for the exception: in `total`,
`best` means the `best` of the function around it. So all the calls of `total` share one record, while each has
its own `left`, `right` and `gap`. And because `best = 0` runs at the start of every call of `largest_gap`, a
second tree starts with a new record.

Here is the tree from above, one row per call, in the order in which the calls finish:

| call on node | `left` | `right` | `gap` | `best` afterwards | returns |
|---|---|---|---|---|---|
| 2 | 0 | 0 | 0 | 0 | 2 |
| 4 | 0 | 0 | 0 | 0 | 4 |
| 8 | 4 | 0 | 4 | 4 | 12 |
| 5 | 2 | 12 | 10 | **10** | 19 |
| 16 | 0 | 0 | 0 | 10 | 16 |
| 1 | 19 | 16 | 3 | 10 | 36 |

Read the last two columns side by side. The returned sums feed the rows further down. The record feeds nothing:
it waits until the end. The call on the root returns 36, a number that nobody asked for, and the function
returns 10.

Step through it on another tree. The drawing of the calls shows what each call returned.

::: trace calls=total
Two numbers behave in different ways. The returned sums travel up the tree, from call to call. `best` stays
where it is and changes only when a gap beats it.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def largest_gap(root):
    best = 0
    def total(node):
        nonlocal best
        if node is None:
            return 0
        left = total(node.left)
        right = total(node.right)
        gap = abs(left - right)
        if gap > best:
            best = gap  #? best
        return left + right + node.val  #? left + right + node.val
    total(root)
    return best

root = TreeNode(5, TreeNode(10, TreeNode(4)),
                TreeNode(3, None, TreeNode(9)))
print(largest_gap(root))
```

The record changed twice: to 4 at the node 10, and to 9 at the node 3. The call on the root found a gap of 2 and
returned 31, the sum of the whole tree. The answer, 9, came from the record.
:::

::: quiz
This function is meant to return the largest difference between the sums of the two subtrees of any node. What
happens when it is called on a tree with at least one node?

```python
def largest_gap(root):
    best = 0
    def total(node):
        if node is None:
            return 0
        left = total(node.left)
        right = total(node.right)
        if abs(left - right) > best:
            best = abs(left - right)
        return left + right + node.val
    total(root)
    return best
```

- [ ] It works: `total` stands inside `largest_gap`, so it can use `best` :: It could read `best` if it only read it. Look for a line in `total` that also assigns to `best`, and ask whose name that makes it.
- [ ] It returns 0: every call of `total` starts with a `best` of its own that is 0 :: Every call does have a `best` of its own here. But which line of `total` ever gives that one the value 0?
- [x] It raises an `UnboundLocalError` :: Right. `total` assigns to `best`, so `best` is a local name of `total` in all of its lines, and the comparison reads it before it has a value. The line `nonlocal best` at the top of `total` cures it.
- [ ] It returns the gap at the root, because the root's call is the last to assign `best` :: The assignment is never reached. Go through the call on the first leaf line by line and stop at the first line that reads `best`.
:::

Now do the bookkeeping by hand, with a different measurement: the record is the largest **sum** of any subtree.
With negative values that need not be the whole tree.

::: hand show=root,records
A recursive function is called on the root of this tree. The call on a node first gets the sum of its left
subtree, then the sum of its right subtree (a missing subtree has the sum 0). It adds its own value: that is the
sum of its own subtree. Just before it returns that sum, it compares it with the record, the largest subtree sum
so far. If the sum is larger than the record, it becomes the new record and is added to `records`. The first
call to finish always sets the first record. Click the nodes at which a new record is set, in the order in which
that happens. Press Done when no further call will set one.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(-6, TreeNode(3, TreeNode(-4), TreeNode(2)), TreeNode(4, TreeNode(5), TreeNode(-1)))
records = []

def total(node):
    if node is None:
        return 0
    left = total(node.left)
    right = total(node.right)
    here = left + right + node.val
    if not records or here > records[-1]:
        records.append(here)  #! pick node
    return here

total(root)
```

The calls finished in the order -4, 2, 3, 5, -1, 4, -6, and their sums were -4, 2, 1, 5, -1, 8 and 3. The
largest, 8, belongs to the subtree of the node 4. The call on the root returned 3, and no record was set there.
:::

## What it costs

Run both versions on a tree that is one long path. Then change `400` to `800`: the slow version takes about four
times as long, the version with one walk about twice.

```python run
import time

class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def total(node):
    if node is None:
        return 0
    return total(node.left) + total(node.right) + node.val

def largest_gap_slow(node):
    if node is None:
        return 0
    here = abs(total(node.left) - total(node.right))
    return max(here, largest_gap_slow(node.left), largest_gap_slow(node.right))

def largest_gap(root):
    best = 0
    def total_and_record(node):
        nonlocal best
        if node is None:
            return 0
        left = total_and_record(node.left)
        right = total_and_record(node.right)
        best = max(best, abs(left - right))
        return left + right + node.val
    total_and_record(root)
    return best

path = None
for v in range(400):
    path = TreeNode(v, path)

for f in (largest_gap_slow, largest_gap):
    start = time.perf_counter()
    answer = f(path)
    print(f"{f.__name__}: {answer}, {(time.perf_counter() - start) * 1000:.2f} ms")
```

- **Time:** one walk, and a fixed amount of work at every node: **O(n)**.
- **Space:** the calls that wait, one for each node on the way down: **O(height)**. The record is one number.

`best = max(best, ...)` is the short way to write the comparison. Use the `if` when something else must be kept
together with the record, for example the node at which it was set.

## When the parent needs two things

A second problem. *Every subtree has an average: the sum of its values divided by the number of its nodes.
Return the highest average of any subtree.*

At a node you measure an average. What does the parent need? The averages of its two subtrees look like the
natural choice, and they are not enough. In the tree below, the left subtree of the root has the average 8 / 3,
about 2.7, and the right one 17 / 2 = 8.5. The average of 2.7, 8.5 and the root's own 7 is about 6.1. The true
average of the whole tree is 32 / 6, about 5.3: the left subtree has more nodes, so it has to count for more.

```text
              7
            /   \
           4     9
          / \     \
         1   3     8
```

::: quiz
A recursive function visits every node of a binary tree once and has to find the highest average of any subtree
(the sum of its values divided by the number of its nodes). What must the call on a child return, so that its
parent can work out the average of its own subtree without walking through the child's subtree again?

- [ ] The average of the child's subtree :: Take a left subtree of 1 node with the average 2, a right subtree of 99 nodes with the average 10, and a parent that holds 6. Can the parent tell which of the two should weigh more?
- [ ] The highest average found anywhere in the child's subtree :: That number may come from a small subtree far below. It is a candidate for the final answer, but the parent cannot build its own average from it.
- [x] The sum and the number of nodes of the child's subtree :: Right. Sums can be added and counts can be added, and one division then gives the parent's average. The average itself goes into the record.
- [ ] The sum of the child's subtree: the parent can see for itself how many children it has :: The division is by the number of all the nodes in the subtree, not by the number of children. Where would the parent get that number from?
:::

So the parent needs two numbers from each child, the **sum** and the **number of nodes**, and every call returns
both, as a tuple. The caller unpacks the tuple into two names:

```python
def highest_average(root):                # the tree is not empty
    best = float("-inf")                  # below every number, so the first average beats it

    def measure(node):                    # returns (sum, number of nodes)
        nonlocal best
        if node is None:                  # 1. empty tree
            return 0, 0
        left_sum, left_count = measure(node.left)        # 2. ask both subtrees
        right_sum, right_count = measure(node.right)
        total = left_sum + right_sum + node.val
        count = left_count + right_count + 1
        best = max(best, total / count)   # 3. record
        return total, count               # 4. return what the parent needs

    measure(root)
    return best
```

| call on node | sum | nodes | average | `best` afterwards |
|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 |
| 3 | 3 | 1 | 3 | 3 |
| 4 | 8 | 3 | 2.67 | 3 |
| 8 | 8 | 1 | 8 | 8 |
| 9 | 17 | 2 | 8.5 | **8.5** |
| 7 | 32 | 6 | 5.33 | 8.5 |

### The record can travel in the tuple

If a call may return two things, one of them may be the record. Then no `nonlocal` is needed. Every call returns
the pair (what the parent needs, the best answer inside this subtree):

```python
def scan(node):                           # returns (sum, largest gap) of the subtree
    if node is None:
        return 0, 0
    left, best_left = scan(node.left)
    right, best_right = scan(node.right)
    best = max(best_left, best_right, abs(left - right))
    return left + right + node.val, best
```

The caller takes the second number: `scan(root)[1]`. The cost is the same. The two jobs are still kept apart:
sums meet only sums, and records meet only records and the new measurement.

::: predict
Every call returns a pair. All the values in the tree are positive. What does this program print?

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def scan(node):
    if node is None:
        return 0, 0
    top_left, n_left = scan(node.left)
    top_right, n_right = scan(node.right)
    below = max(top_left, top_right)
    here = 1 if node.val > below else 0
    return max(below, node.val), n_left + n_right + here

root = TreeNode(5, TreeNode(8, TreeNode(2), TreeNode(6)), TreeNode(4, TreeNode(7)))
print(scan(root))
```

The first number of a pair is the largest value of the subtree, which the parent needs. The second counts the
nodes that are larger than everything below them. The leaves 2, 6 and 7 count, because `below` is 0 for them.
The 8 is larger than 6 and counts. The 4 is not larger than 7, and the root 5 is not larger than 8. So the pair
is `(8, 4)`. If you answered `(8, 1)`, you left out the leaves, which have nothing below them to beat.
:::

::: note Coming from Java or C++
There is no `nonlocal` in either language. In Java the record is usually a field of the class, or an array with
one cell that is passed along. In C++ it is a reference parameter, `int& best`. In Python an integer that is
passed as an argument cannot be changed for the caller, so use `nonlocal` or return a pair. Avoid a variable at
the top of the file: it still holds the record of the last tree when the function is called again.
:::

## Your turn

::: arrange
Build the function that returns the largest sum of any subtree, which you did by hand above. To keep the program
short, a tree is written as a tuple `(value, left subtree, right subtree)`, and `None` is the empty tree.

```python
def largest_sum(root):
    best = float("-inf")
    def total(node):
        nonlocal best
        if node is None:
            return 0
        here = node[0] + total(node[1]) + total(node[2])
        best = max(best, here)
        return here
    total(root)
    return best

print(largest_sum((-5, (4, (-1, None, None), (6, None, None)), (-2, None, None))))
```
:::

::: exercise ltree07 complete
The recursion is written for you. Fill in the last two steps: what is recorded at a node, which is a count this
time, and what the parent needs.
:::

::: exercise ltree08 write
Now all four steps on your own. Say the two sentences first: "the parent needs ..." and "at a node I measure
...". The parent needs to know two things about each child here.
:::

::: explain
A recursive function finds the largest difference between the sums of the two subtrees of any node. It returns
the sum of the subtree and keeps the largest difference in a variable outside the recursion. Why does it not
return the largest difference found so far, which is what the caller wants in the end?
---
The return value goes to the parent, and the parent needs it to work out its own difference: for that it needs
the sums of its two subtrees. The largest difference inside a subtree does not tell what the subtree adds up to.
The answer may also come from a node far below, and the calls above that node have no use for it. So the sum is
returned, and the largest difference is kept in one place that all the calls share.
:::

## How to recognise it

Look for a problem that asks for the best, the largest or the number of something **at any node**, or **anywhere
in the tree**. Then ask the test question: "if I had this answer for both subtrees, could I work out the answer
for this node?" If something is missing, the missing thing is what you return, and the answer is what you
record.

You do not need a record when the answer for a subtree is the very thing its parent needs, as with a sum or a
count of all the nodes: then the three steps of the first lesson are enough. And when a node has to know
something about the nodes **above** it, such as its depth, a return value is of no use: pass that down as a
parameter.

Next, use it under the clock in the gym: alg39 asks for the diameter of a binary tree. Read what is measured,
and say the two sentences before you write a line of code.
