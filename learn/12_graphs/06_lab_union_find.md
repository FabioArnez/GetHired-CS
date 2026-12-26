+++
id = "lab5"
title = "Lab: build union-find"
minutes = 60
kind = "lab"
tier = "deep"
requires = ["graph1", "lab1"]
leads_to = ["alg60", "alg88"]
summary = "Build the structure that answers 'are these two connected?' while edges keep arriving: a forest in one list, union by size and path compression."
+++

**After this lab you can** build a union-find structure from two plain lists, with union by size and path
compression, and say when it beats a fresh walk of the graph and when it cannot be used at all.

## What you will build, and why

In the first lesson of this module you answered "can I get from a to b?" with a walk: start at a, keep a `seen`
set, and look whether b turns up. For a graph with V nodes and E edges that costs O(V + E), and for a single
question that is a fair price.

Now change the situation. The edges are not all there at the start. They arrive one at a time, and between the
arrivals somebody keeps asking "are these two connected now?". Think of cables that are plugged in between
computers while a monitor asks, after every cable, whether two machines can reach each other. A fresh walk for
every question costs O(V + E) each time, so q questions cost O(q × (V + E)). Almost all of that work is done
again and again, because one new edge changes very little.

**Union-find** is a structure made for this mix of arriving edges and questions. Its other name is *disjoint
sets*: sets that have no item in common. It does not keep the edges at all. It keeps only what the questions
need, which is who belongs together. Your class `DisjointSets` holds n items, numbered 0 to n − 1, sorted into
**groups**. A group is what the first lesson called a connected component: the items that the edges so far join
to each other, directly or through other items. An edge between two groups melts them into one, and "are these
two connected?" becomes "are they in the same group?". When the lab is finished, both take practically constant
time.

This is how the finished class is used:

```text
d = DisjointSets(6)        six items, 0 to 5, each alone in a group of its own
d.count()          ->  6        the number of groups
d.union(0, 1)      ->  True     an edge between 0 and 1: two groups became one
d.union(3, 4)      ->  True
d.union(1, 0)      ->  False    0 and 1 were together already: nothing changes
d.connected(1, 3)  ->  False
d.union(1, 4)      ->  True     the group of 0 and 1 and the group of 3 and 4 become one
d.connected(0, 3)  ->  True     although no edge between 0 and 3 ever arrived
d.count()          ->  3
d.size_of(3)       ->  4        the group of 3 has four items
d.groups()         ->  [[0, 1, 3, 4], [2], [5]]
```

`DisjointSets` is a class with fields and methods. The section "A class in five minutes" of the lab on the
dynamic array has the reminders. As in every lab, the lesson shows no finished code: you get the design, the
rules that must hold, two operations to do by hand, and tests for each of the five steps.

## The design: a forest in one list

How can "who belongs together" be stored so that two groups melt quickly? The first idea is a list with a
group number for every item. It answers "same group?" with one comparison. But melting two groups means writing
a new number at every item of one of them, which is O(n) for a single union.

Union-find stores less. Every item remembers **one other item of its own group**, called its **parent**. One
item of each group has nobody to point at and is its own parent: it is the **root** of the group. That is the
whole structure: a list `parent`, in which `parent[x]` is the parent of item x.

```text
eight items in three groups: {0, 1, 2, 5}, {3, 4, 7} and {6}

index:     0   1   2   3   4   5   6   7
         +---+---+---+---+---+---+---+---+
parent:  | 0 | 0 | 0 | 3 | 3 | 2 | 6 | 3 |
         +---+---+---+---+---+---+---+---+

the same list drawn as trees, every item under its parent:

        0              3           6
       / \            / \
      1   2          4   7
          |
          5                        the roots are 0, 3 and 6: the cells that hold their own index
```

Each group is a tree, with a root at the top as in the module on trees. Two things are different here. A node
knows its parent and not its children, so every walk goes upwards. And a node may have any number of children.
Several trees side by side are called a **forest**. A tree of this forest is not a picture of the edges that
arrived. It is bookkeeping: all it says is "these items are one group, and this root stands for them".

**`find(x)`** follows the parents from x until it stands on an item that is its own parent, and returns that
item, the root. In the drawing, `find(5)` goes from 5 to 2 to 0 and returns 0, and `find(6)` returns 6 without
a step.

The root is the name of the group. So **`connected(a, b)`** is two finds and one comparison: do both walks end
at the same root?

### Four rules that every method keeps

These are the invariants: true before every call, and true again after it.

1. **Every walk upwards ends at a root.** No chain of parents leads back to an item it has passed.
2. **One root per group.** Two items are in the same group exactly when their walks end at the same root.
3. **A root knows the size of its group.** A second list, `size`, holds for every root the number of items in
   its tree. The entry of an item that is not a root is out of date, and nobody reads it.
4. **The number of groups is kept, not counted.** It starts at n and drops by one with every union that melts
   two groups.

Rule 2 talks about roots only. The shape of a tree, who hangs under whom below the root, is free. Both
improvements of this lab use that freedom to keep the walks short.

## `union`: one root goes under the other

`union(a, b)` has to make one group out of two, and a single write into `parent` does it: the **root** of one
group gets the root of the other group as its parent. Everything that hung under that root still hangs under
it, so the whole group comes along.

```text
union(5, 4) on the forest above: the root of 5 is 0, and the root of 4 is 3

        0              3                           0
       / \            / \                        / | \
      1   2          4   7          ->          1  2  3          cell 3 of parent now holds 0:
          |                                        |  / \        one write, and three items moved
          5                                        5 4   7
```

So `union` begins with two finds. If both return the same root, a and b are in one group already: nothing is
written, the number of groups stays, and `union` returns `False`. The well-known mistake is to skip the finds
and to link the two items that were named. The first question after the exercise shows what that does.

## Union by size: keep the trees shallow

`find` takes one step for every level it climbs, so everything depends on how deep the trees become. That is
decided in `union`, by the choice of which root goes under which. Suppose the root of the first item's group
always goes under the root of the second item's group, and these unions arrive: (0, 1), (1, 2), (2, 3), (3, 4).

```text
always "first under second"                    always "the smaller group under the larger"

    4                                                   0
    |                                                / | | \
    3                                               1  2 3  4
    |
    2                                          every item is one step from the root
    |
    1
    |
    0       find(0) climbs 4 steps here, and n - 1 steps when n items arrive like this
```

The tree on the left is a linked list standing on its end, and `find` on it is O(n): no better than the walk
of the graph that you wanted to avoid.

The repair is one comparison. **Union by size**: the root of the group with fewer items goes under the root of
the group with more items. In this lab a tie goes to the first argument: when both groups have the same size,
the root of b's group goes under the root of a's group. This is what rule 3 is for.

Here is why that keeps `find` short. Pick any item and count how often it gets one step further from its root.
That happens only when its root is put under another root, and only the root of the group that is not the
larger one is ever put under. So each extra step leaves the item in a group at least twice as large as before.
A group cannot double more than log₂ n times, because then it holds all n items. No item is ever more than
log₂ n steps from its root: at most 10 steps among a thousand items, and at most 20 among a million.

::: hand show=parent,todo forest=parent values=parent[size]
Eight items, 0 to 7, each alone in a group of its own. The pairs in `todo` are joined one at a time, the first
row first, with union by size: find the root of each of the two items, then put the root of the smaller group
under the root of the larger group. If both groups have the same size, the root of the second item's group goes
under the root of the first item's group. The small number at a root is the size of its group, and an item
that is not a root shows 0. For each pair, click the root that is put under the other root: its cell in the
list `parent`, or its node in the trees below the list. Press Done when `todo` is empty.

```python
parent = [0, 1, 2, 3, 4, 5, 6, 7]
size = [1, 1, 1, 1, 1, 1, 1, 1]
todo = [(0, 1), (2, 3), (4, 0), (3, 1), (5, 6), (7, 5), (6, 3)]
while todo:
    a, b = todo[0]
    ra = a
    while parent[ra] != ra:
        ra = parent[ra]
    rb = b
    while parent[rb] != rb:
        rb = parent[rb]
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    del todo[0]  #! pick parent[rb]
    parent[rb] = ra
    size[ra] += size[rb]
    size[rb] = 0
```

Seven unions, and no item is more than two steps from the root 0. Being named first did not decide anything:
in (4, 0) the 4 was alone, so it went under 0, which already had a partner, and in (7, 5) the 7 went under 5 for
the same reason. In (3, 1) and (6, 3) neither of the named items was touched: their roots were found first, 2
and 0, then 5 and 0, and the root with the smaller group went under the other one.
:::

## Path compression: every find tidies up

Union by size makes `find` O(log n). The second improvement needs a few lines and brings the cost close to
O(1). When `find(x)` arrives at the root, it has learnt the root of every item it passed on the way. **Path
compression** writes that down: every item on the walked path gets the root as its parent.

```text
find(7) with path compression

before: the walk is 7, 6, 4, 0                      after: 6 and 7 hang directly under 0

            0                                               0
          / | \                                        / /  |  \ \
         1  2  4                                      1 2   4   6 7
            |  | \                                      |   |
            3  5  6                                     3   5
                  |
                  7

parent:  [0, 0, 0, 2, 0, 4, 4, 6]                   parent:  [0, 0, 0, 2, 0, 4, 0, 0]
```

The groups are the same before and after. Only the shape of one tree has changed, and rule 2 leaves the shape
free. Item 5 was beside the path, not on it, so it keeps its parent 4. Its turn comes when somebody asks for it.

Two things to watch when you write it:

- **The walk is made twice.** The first walk only looks for the root. The second walk starts at x again and
  writes. In the second walk, the moment you write a new parent into a cell, the old way up from that item is
  gone. It is the trap you know from rewiring linked lists: save where you are going before you cut the link.
- **Use loops, not recursion.** A `find` that calls itself is short, but it goes one call deeper for every item
  of the path, and Python stops at about 1000 open calls. With union by size your own trees never get that
  deep. A forest that comes from somewhere else can be much deeper, and one test plants a chain of 50 000
  items.

::: hand show=parent,todo,roots forest=parent
Find the root of each item in `todo`, the first cell first, with path compression. For one find, click the item
itself, then its parent, then the parent of that one, and so on, until you have clicked the root. Click cells
of the list `parent` or nodes of the trees below it, not cells of `todo`. After your click on the root, the
root is added to `roots`, and every item that you passed is hung directly under it: look at the trees again
before you start the next find. Press Done when `todo` is empty.

```python
parent = [0, 0, 0, 2, 0, 4, 4, 6]
todo = [7, 6, 5]
roots = []
while todo:
    x = todo[0]
    path = []
    while parent[x] != x:
        path.append(x)  #! pick parent[x]
        x = parent[x]
    roots.append(x)  #! pick parent[x]
    for y in path:
        parent[y] = x
    del todo[0]
```

The first find climbed three steps, from 7 past 6 and 4 to 0, and then hung 7 and 6 under the root, where 4
was already. So the find for 6 was a single step, where it would have been two before. Item 5 was beside that
path and still hung under 4: its find took two steps, and only then moved it up as well. From now on, a find
for any of these items is one step.
:::

### What it all costs

With union by size alone, `find` is O(log n), and `union` and `connected` are two finds each. With path
compression as well, a long series of operations costs practically O(1) for each of them. The exact statement
is O(α(n)) per operation, averaged over the series, where α is the inverse Ackermann function: a function that
grows so slowly that it is below 5 for every n that a computer could ever hold. In an interview, say
"practically constant per operation, with union by size and path compression". The memory is two lists of n
numbers.

## Build it

::: exercise llab05 build
Open the file and read its docstring: it states every method, what it returns, which errors it raises, the
rule for ties, and what `find` must leave behind in `self.parent`. Then work through the five steps in order,
and run the tests after each one. The tests read `self.parent` after your calls, and some of them write a
forest of their own into it before they call `find`.
:::

## What it costs, and why it is built this way

::: quiz
A union-find structure holds five items in a list of parents, in which a root is its own parent:

```text
index:     0  1  2  3  4
parent:   [0, 0, 1, 3, 3]          the trees:    0 <- 1 <- 2      and      3 <- 4
```

To join the group of 2 with the group of 4, a programmer links the two items themselves: cell 2 of `parent`
is overwritten with 4. What is the result?

- [ ] One group of five items: 2 and 4 have the same root now, and that is all a union has to achieve :: Follow the parents from item 1, and then from item 2, in the list after the write. Do the two walks end at the same root?
- [x] Two groups, but not the right ones: 2 has moved over to 3 and 4, and 0 and 1 were left behind :: Right. Only item 2 moved, so 0 and 1 are no longer connected to it, although they were before. Writing the root 0 under the root 3, or 3 under 0, takes a whole tree along, because every item of a group hangs under its root.
- [ ] A cycle: following the parents from 2 never ends :: Follow them: from 2 to 4, from 4 to 3, and 3 is its own parent, so the walk ends. A cycle needs a write that puts an item under something in its own tree.
- [ ] One group of five items in a tree that is deeper than necessary: the mistake costs time, not correctness :: Depth is not the damage here. Before the write, 1 and 2 were connected. Follow both of their walks in the list after the write.
:::

::: predict
A union-find structure joins 1024 items into one group, one union at a time. With no rule for which root goes
under which, the unions can arrive so that every union makes the tree one level deeper, and the tree ends up as
a chain. With union by size, an item gets one level deeper only when the group it is in at least doubles. This
program works out the longest climb to the root in both cases. What does it print?

```python
n = 1024
chain = n - 1              # in a chain, the bottom item climbs past all the others

by_size = 0
group = 1                  # the group of one item, as it grows
while group < n:
    group = group * 2      # one level deeper needs at least a doubling
    by_size += 1
print(chain, by_size)
```

1023 steps against 10. A group that starts with one item can double ten times before it holds all 1024, so no
item is ever more than ten steps from its root: that is log₂ 1024. For a million items the two numbers are
999 999 and 20. One comparison of two sizes in `union` is the whole difference between O(n) and O(log n) for
`find`.
:::

::: quiz
A union-find structure with path compression holds this list of parents, in which a root is its own parent.
Then `find(4)` is called.

```text
index:     0  1  2  3  4  5
parent:   [0, 0, 1, 2, 3, 3]       one tree:   0 <- 1 <- 2 <- 3 <- 4    and 5 hangs under 3 too
```

What is in `parent` afterwards?

- [ ] `[0, 0, 1, 2, 3, 3]`: a find only reads, so the list is as it was :: A find without compression only reads. With path compression it also writes: it has learnt the root of every item it passed, and it stores that.
- [ ] `[0, 0, 1, 2, 0, 3]`: the item that was asked for points at the root now :: Item 4 does point at the root afterwards. But the walk passed 3 and 2 as well, and their root is known too. What happens to them?
- [x] `[0, 0, 0, 0, 0, 3]`: every item of the walked path points at the root :: Right. The walk was 4, 3, 2, 1, 0, so 4, 3 and 2 now hang directly under 0, where 1 was already. Item 5 was not on the path and keeps its parent 3. It profits all the same: 3 is one step from the root now, so the next `find(5)` takes two steps where it would have taken four.
- [ ] `[0, 0, 0, 0, 0, 0]`: the whole tree is flattened :: A find knows only the items it has passed. The list leads from an item to its parent and never to its children, so the walk from 4 cannot know that 5 exists.
:::

::: explain
A union-find structure answers "are a and b connected?" in practically constant time while edges keep
arriving. Name two questions about the same network that it cannot answer, and say why not.
---
It cannot say by which route a and b are connected, or how few edges a route needs. It never stored the edges:
a parent in its trees is bookkeeping and usually not an edge that arrived, and path compression rewires the
trees all the time. For a route you need the graph itself and a search. And it cannot take an edge away again.
A union melts two groups and forgets which edge did it, and whether a group falls apart when one edge goes
depends on all the other edges, which are not stored. When edges are removed as well, walk the graph afresh, or
build the structure again from the edges that are left.
:::

::: note What Python offers instead
Nothing in the standard library: union-find is one of the few classic structures that you write yourself, in
an interview too. Often you do not need it. When all edges are known before the first question, one walk per
connected component, as in the first lesson of this module, writes a group number at every node in O(V + E),
and each question is then a comparison of two numbers. Union-find earns its place when edges and questions
are mixed. Outside the standard library, SciPy has `scipy.cluster.hierarchy.DisjointSet`.
:::

## What you have now

You have built a structure of two lists and about thirty lines, and you know what each line is for: the walk
to the root, the link from root to root, the comparison of sizes that keeps the trees shallow, and the second
walk that flattens a path. The gym exercises `alg60` (Redundant Connection) and `alg88` (Connected Components
and Graph Valid Tree) are built on it. What to do with the structure there is their own work, and there you
write it again from memory, in a few minutes.
