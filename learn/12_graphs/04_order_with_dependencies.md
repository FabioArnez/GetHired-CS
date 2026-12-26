+++
id = "graph4"
title = "Directed graphs: an order that respects the arrows"
minutes = 45
tier = "core"
requires = ["graph3"]
leads_to = ["alg56", "alg89"]
summary = "Put things that depend on each other in a workable order by counting what each one still waits for, and notice when no order exists."
+++

**After this lesson you can** read "x must come before y" as an arrow in a graph, put the nodes in an order
that respects every arrow by counting what each node still waits for, tell from the same procedure that the
arrows run in a circle and no order exists, and turn sentences about "before" and "needs" into such a graph.

## Start with a guess

Try the question below before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
Five jobs are done one after the other. Four rules say which job must come before which:

```text
A before C        B before C        C before D        B before E
```

Which of these orders breaks none of the rules?

- [ ] A, C, B, E, D :: Check the rule "B before C" against this order: where do B and C stand?
- [x] B, E, A, C, D :: Right. B stands before C and before E, A stands before C, and C stands before D. It is not the only order that works: A, B, C, D, E does too.
- [ ] A, B, D, C, E :: Check the rule "C before D" against this order.
- [ ] E, B, A, C, D :: Check the rule "B before E" against this order.
---
Checking an order against the rules is quick. This lesson is about finding one, when there are thousands of
jobs and rules.
:::

## An arrow means "must come before"

The graphs of the last lesson were undirected: if `B` was in the list of `A`, then `A` was in the list of `B`.
This lesson is about **directed** graphs, which the lesson on graphs introduced with "who follows whom": every
edge points one way. Such an edge is drawn as an **arrow** from `u` to `v`, written u → v. In this lesson the
arrow u → v says: **`u` must come before `v`**.

Cooking a plate of pasta is full of such rules. The water must boil before the pasta is cooked, the onions are
chopped before they are fried, and so on:

```text
    boil ----> cook ----+
                        |
                        v
    chop ----> fry ---> mix ----> serve
                                    ^
                                    |
    grate --------------------------+
```

As a dict, `adj[u]` lists the nodes that `u` points to, and only those. An arrow is stored once, in the list of
the node it leaves:

```python
adj = {
    "boil": ["cook"],
    "chop": ["fry"],
    "grate": ["serve"],
    "cook": ["mix"],
    "fry": ["mix"],
    "mix": ["serve"],
    "serve": [],             # nothing waits for `serve`, but it still needs its entry
}
```

An order of all the nodes in which every arrow points forwards, from an earlier node to a later one, is called
a **topological order**. `boil, chop, grate, cook, fry, mix, serve` is one. So is
`chop, fry, grate, boil, cook, mix, serve`. There are usually several, because the arrows say nothing about
pairs such as `boil` and `chop`. That is also why `sorted` cannot do this job: sorting must be able to compare
any two items, and here most pairs have no rule at all.

## Count what each node waits for

When may a task start? When every task that points to it is done. So count, for every node, the arrows that
**end** at it. That number is called the **in-degree** of the node: it says how many things the node waits
for. A node with in-degree 0 waits for nothing. Call such a node **free**.

```python
indeg = {node: 0 for node in adj}        # every node starts at 0
for node in adj:
    for nxt in adj[node]:                # the arrow node -> nxt
        indeg[nxt] += 1                  # ends at nxt
```

For the pasta:

| node | boil | chop | grate | cook | fry | mix | serve |
|---|---|---|---|---|---|---|---|
| in-degree | 0 | 0 | 0 | 1 | 1 | 2 | 2 |

The loops look at every node once and at every arrow once: O(V + E) for V nodes and E arrows.

::: predict
`adj[u]` lists the nodes that `u` points to. The program counts, for every node, the arrows that end at it.
What does it print?

```python
adj = {"a": ["b"], "b": ["c"], "c": [], "d": ["b", "c"], "e": ["a"]}
indeg = {node: 0 for node in adj}
for node in adj:
    for nxt in adj[node]:
        indeg[nxt] += 1
print([node for node in adj if indeg[node] == 0], indeg["b"], indeg["c"])
```

Arrows end at `b` from `a` and from `d`, and at `c` from `b` and from `d`: two each. No arrow ends at `d` or at
`e`, so those two are free. If you answered `['c']` for the list, you counted the arrows that **leave** a node,
which is the length of its own list. Nothing leaves `c`, but two things must come before it.
:::

## The procedure: take what is free

A free node can go first: nothing has to come before it. Once it is done, its arrows no longer hold anybody
back, so the nodes it points to wait for one thing fewer. That may set some of them free, and so on:

1. **Count the in-degrees.**
2. **Collect the nodes that wait for nothing.**
3. **Take one of them.** It is the next node of the order.
4. **Lower the count of every node it points to.**
5. **Collect what has become free**: every node whose count has dropped to 0. Go back to step 3 until nothing
   is free.

For the pasta, with the free nodes waiting in a queue:

| node taken | counts lowered | free afterwards (front on the left) |
|---|---|---|
| (start) | | boil, chop, grate |
| boil | cook: 1 → 0 | chop, grate, cook |
| chop | fry: 1 → 0 | grate, cook, fry |
| grate | serve: 2 → 1 | cook, fry |
| cook | mix: 2 → 1 | fry |
| fry | mix: 1 → 0 | mix |
| mix | serve: 1 → 0 | serve |
| serve | | nothing |

The nodes were taken in the order `boil, chop, grate, cook, fry, mix, serve`, and that is a topological order.
The reason is in step 3: a node is taken only when its count is 0, and its count reaches 0 only when every node
that points to it has been taken. So every arrow points from an earlier node to a later one.

In step 3 any free node will do. A queue takes the one that has been free longest, a stack the newest, and
each choice gives a valid order, often a different one. Now do it yourself, with a rule that picks by name.

::: hand show=adj,order graph=adj values=adj[indeg] shade=adj[order]
Put the nodes of this graph in an order that respects every arrow. The number on a node is its count: how many
arrows end at it from nodes that have not been taken yet. Click a node that has not been taken and has the
count 0 to take it; the counts of the nodes it points to then drop by 1. When several such nodes are free, take
the one that comes first in the alphabet. Press Done when every node has been taken.

```python
adj = {
    "B": ["D"],
    "E": ["D", "A"],
    "D": ["C"],
    "A": ["C", "G"],
    "C": ["F"],
    "G": ["F"],
    "F": [],
}
indeg = {x: 0 for x in adj}
for u in adj:
    for v in adj[u]:
        indeg[v] += 1
order = []
free = sorted(x for x in adj if indeg[x] == 0)
while free:
    u = free.pop(0)
    order.append(u)  #! pick adj[u]
    for v in adj[u]:
        indeg[v] -= 1
        if indeg[v] == 0:
            free.append(v)
    free.sort()
```

`D` waited for two nodes: taking `B` lowered its count to 1, and only `E` set it free. `G` was free early and
was still taken late, because the rule preferred `C` and `D`. With another rule for choosing among the free
nodes you would have got another order, and every arrow would still point forwards.
:::

## A circle of arrows: nothing is free

Arrows can contradict each other. Do the procedure once more, on a graph where that happens.

::: hand show=adj,order graph=adj values=adj[indeg] shade=adj[order]
Try to put the nodes of this graph in an order that respects every arrow. The number on a node is its count:
how many arrows end at it from nodes that have not been taken yet. Click a node that has not been taken and has
the count 0 to take it, the first in the alphabet if several are free; the counts of the nodes it points to
then drop by 1. This time you may get stuck: if nodes are left and none of them has the count 0, nothing more
can be taken. Press Done as soon as no node can be taken.

```python
adj = {
    "A": ["B", "C"],
    "B": ["D"],
    "C": ["F"],
    "D": ["E"],
    "E": ["B", "G"],
    "F": [],
    "G": [],
}
indeg = {x: 0 for x in adj}
for u in adj:
    for v in adj[u]:
        indeg[v] += 1
order = []
free = sorted(x for x in adj if indeg[x] == 0)
while free:
    u = free.pop(0)
    order.append(u)  #! pick adj[u]
    for v in adj[u]:
        indeg[v] -= 1
        if indeg[v] == 0:
            free.append(v)
    free.sort()
```

Three nodes were taken and four are left, each with the count 1. `B` waits for `E`, `E` waits for `D`, and `D`
waits for `B`: a circle in which everybody waits for somebody else. `G` is not on the circle, but it waits for
`E`, so it is stuck as well.
:::

A path that comes back to where it began is a **cycle**. In a directed graph a cycle has to follow the arrows
all the way round: here B → D → E → B. With a cycle there is no topological order at all, since `B` would have
to stand before `D`, `D` before `E`, and `E` before `B`.

The procedure finds this out without looking for it. A node on a cycle waits for the node before it on the
cycle, which waits for the one before that, all the way round. None of their counts can reach 0, so none of
them is ever taken, and neither is anything that waits for them. That gives a test:

**Count the nodes that are taken. If fewer are taken than exist, the graph has a cycle and no order exists. If
all are taken, the order in which they were taken is valid, so there is no cycle.**

::: quiz
A directed graph has 9 nodes. The procedure "take a node whose count is 0, lower the counts of the nodes it
points to" stops after 6 nodes, because none of the remaining 3 has the count 0. What follows?

- [ ] The graph is in two separate parts, and the procedure must be started again in the other part :: The procedure starts with every node whose count is 0, wherever it lies, so separate parts are handled in one run. What else can keep a count above 0 for ever?
- [x] The graph has a cycle, and no order of all 9 nodes respects every arrow :: Right. A count stays above 0 for ever only if the node waits for something that is never taken, and following "waits for" from node to node among the 3 leftovers must come back to a node already passed.
- [ ] All 3 remaining nodes lie on one cycle :: Some of them do. But a node can also be left over because it waits for a node on a cycle without being on one itself.
- [ ] The 6 nodes that were taken are in a wrong order :: Each of the 6 was taken after everything that points to it. The trouble is with the 3 that could not be taken.
:::

## The same machinery, another question

The procedure is worth more than one order. Here it answers a different question about the same arrows.

*Every task takes one round, and there are as many helpers as you like, so every task that is free is done at
once. A task that waits for others can be done in the round after the last of them. How many rounds does the
whole job take? If the arrows run in a circle the job cannot be done: return `None`.*

The five steps stay. One dict is new: `when[node]` is the round in which `node` is done.

```python
from collections import deque

def rounds(adj):
    indeg = {node: 0 for node in adj}            # 1. count the in-degrees
    for node in adj:
        for nxt in adj[node]:
            indeg[nxt] += 1
    when = {}
    queue = deque()
    for node in adj:                             # 2. collect what waits for nothing
        if indeg[node] == 0:
            when[node] = 1                       #    it is done in round 1
            queue.append(node)
    while queue:
        node = queue.popleft()                   # 3. take one
        for nxt in adj[node]:
            indeg[nxt] -= 1                      # 4. lower the count of what it points to
            if indeg[nxt] == 0:                  # 5. collect what has become free
                when[nxt] = when[node] + 1
                queue.append(nxt)
    if len(when) < len(adj):                     # fewer taken than exist: a cycle
        return None
    return max(when.values())
```

Set this beside the breadth-first search of the last lesson. The loop is the same, and so is the line that
gives a node its number. The difference is the moment at which a node joins the queue. There it joined the
**first** time the search met it, and got the fewest steps. Here it joins the **last** time, when its count
reaches 0 and everything it waits for is done.

Why is `when[node] + 1` the right round? The queue hands the tasks out in the order of their rounds, as
breadth-first search hands the nodes out in the order of their distances. So the task that lowers a count to 0
is done no earlier than any other task that `nxt` waited for, and `nxt` can follow in the next round. This
leans on every task taking exactly one round. When tasks take different times, the task that sets `nxt` free
need not be the one that finishes last: that is the twist of the `write` exercise below.

For the pasta, `rounds` returns 4: `boil`, `chop` and `grate` in round 1, `cook` and `fry` in round 2, `mix` in
round 3, `serve` in round 4. Step through the loop on a breakfast. The counting is done already: `indeg` holds
its result, and the drawing writes it on the nodes.

::: trace graph=adj values=adj[indeg] shade=adj[when,queue] queue=queue
Watch the counts on the nodes fall. A node joins the queue at the moment its count reaches 0.

```python
from collections import deque

adj = {
    "boil": ["brew"], "slice": ["toast"], "brew": ["serve"],
    "toast": ["serve"], "serve": ["eat"], "eat": [],
}
indeg = {"boil": 0, "slice": 0, "brew": 1, "toast": 1,
         "serve": 2, "eat": 1}
queue = deque([t for t in adj if indeg[t] == 0])
when = {t: 1 for t in queue}
while queue:
    node = queue.popleft()
    for nxt in adj[node]:
        indeg[nxt] -= 1  #? indeg[nxt]
        if indeg[nxt] == 0:
            when[nxt] = when[node] + 1  #? when[nxt]
            queue.append(nxt)
print(max(when.values()))
```

When `brew` was taken, the count of `serve` fell to 1 and nothing else happened: `serve` still waited for
`toast`. It joined the queue one node later, and its round is one more than the round of `toast`.
:::

::: predict
Every task takes one round, and a task is done in the round after the last of the tasks it waits for. `adj[u]`
lists the tasks that must wait for `u`, `indeg[t]` is the number of tasks that `t` waits for, and `when[t]` is
the round in which `t` is done. What does the program print?

```python
from collections import deque

adj = {"a": ["b", "c"], "b": ["c"], "c": ["d"], "d": [], "e": ["d"]}
indeg = {"a": 0, "b": 1, "c": 2, "d": 2, "e": 0}
when = {"a": 1, "e": 1}
queue = deque(["a", "e"])
while queue:
    node = queue.popleft()
    for nxt in adj[node]:
        indeg[nxt] -= 1
        if indeg[nxt] == 0:
            when[nxt] = when[node] + 1
            queue.append(nxt)
print(when["c"], when["d"])
```

`c` waits for `a` and for `b`. Taking `a` lowers its count to 1 and sets `b` free for round 2. Only when `b` is
taken does `c` become free, so `c` is done in round 3, and `d`, which waits for `c` and for `e`, in round 4. If
you answered `2 2`, you gave each task one more than the **first** task it waits for, as a breadth-first
search would. A task has to wait for the **last** one.
:::

## What it costs

- **Time:** counting looks at every arrow once. In the loop every node is taken at most once, and when it is
  taken, each of its arrows lowers one count. **O(V + E)** in all.
- **Space:** the counts and the queue hold at most V entries: **O(V)**, next to the graph itself.

A depth-first walk can produce a topological order as well; this lesson stays with the counts, which find the
cycles on the way.

## From sentences to arrows

In many problems nobody hands you the dict. You get sentences: "the walls must stand before the roof goes on",
"package x needs package y", "team x beat team y". Each sentence is one arrow, and seeing that is half the
work. Decide once which way your arrows point, and keep to it. In this lesson an arrow runs **from what comes
first to what has to wait**. So "y needs x" is the arrow x → y, the other way round from how the sentence reads.

From a list of pairs `(first, later)`, the arrows and the counts can be built in one pass:

```python
def build(nodes, pairs):
    adj = {node: [] for node in nodes}       # every node gets an entry, also one without arrows
    indeg = {node: 0 for node in nodes}
    for first, later in pairs:               # "first must come before later"
        adj[first].append(later)             # the arrow first -> later
        indeg[later] += 1                    # one more thing that `later` waits for
    return adj, indeg
```

::: quiz
A package manager stores, for every package, the packages it needs:

```python
needs = {"app": ["lib", "log"], "lib": ["core"], "log": ["core"], "core": []}
```

A package may be installed only after everything it needs. You want an install order from the procedure "take
what waits for nothing, lower the counts of what waits for it". Which statement is right?

- [ ] `needs` can be used as `adj` as it stands: its lists are the arrows :: In `adj`, the list of a node holds the nodes that wait for it. The list of `"app"` holds the packages that `"app"` waits for. Which way round is that?
- [x] `len(needs[p])` is the in-degree of `p`, and the lists of "who waits for `p`" still have to be built :: Right. This dict stores every arrow at the node where it ends: it says what a package waits for. Lowering the counts needs the other direction, from a package to the packages that wait for it, so build that dict from this one.
- [ ] `"app"` is taken first, because no other package needs it :: Nothing waits for `"app"`, which makes it the last one. The first to be taken must wait for nothing itself: which package needs nothing?
- [ ] No order exists, because `"lib"` and `"log"` both need `"core"` :: Two packages that wait for the same third one are no contradiction. A contradiction needs a circle: a package that, through others, needs itself.
:::

::: note Coming from Java or C++
The counts are an `int[]` when the nodes are numbered from 0 to n - 1, and a `HashMap` otherwise; the queue is
an `ArrayDeque`. Give every node an entry in `adj`, also a node that nothing leaves: a Python dict raises
`KeyError` for a missing key, it does not hand back an empty list. And do not delete arrows or nodes from the
graph to "remove" a node that was taken: lowering a count does the same in O(1) and leaves the graph as it was.
:::

## Your turn

::: arrange
The counts of this graph are given. `free` is a plain list used as a stack, since any free node may be taken
next. Build the program that prints the nodes that can never be taken.

```python
adj = {"a": ["b"], "b": ["c"], "c": ["d"], "d": ["b", "e"], "e": []}
indeg = {"a": 0, "b": 2, "c": 1, "d": 1, "e": 1}
free = ["a"]
while free:
    node = free.pop()
    for nxt in adj[node]:
        indeg[nxt] -= 1
        if indeg[nxt] == 0:
            free.append(nxt)
print([node for node in adj if indeg[node] > 0])
```
:::

::: exercise lgraph07 complete
Counting what a task waits for, in the middle of a job: some tasks are finished already. The loops are written
for you. Fill in which arrows still count, and which tasks are collected.
:::

::: exercise lgraph08 write
Now the whole procedure on your own, from pairs, with tasks that take different times. Decide first what each
task has to remember about the tasks it waits for.
:::

::: explain
To put the nodes of a directed graph in order, a procedure keeps for every node a count of the arrows that end
at it from nodes not yet taken, and it takes a node only when that count is 0. Why does the order in which the
nodes are taken respect every arrow? And why is a node that lies on a cycle never taken?
---
The count of a node reaches 0 only when every node that points to it has been taken, so the node comes after
all of them, and every arrow points forwards in the order. On a cycle every node has an arrow from the node
before it on the cycle. Whichever of them you hope to take first still has that arrow coming in from a node
that is not taken, so none of them is ever first, and their counts never reach 0.
:::

## How to recognise it

Reach for this procedure when a problem gives you things and rules of the form **"x before y"**: tasks and what
they depend on, courses and what they require, steps of a build, an order that must agree with a set of
observations. The question is one of three: give an order that respects every rule, say whether any such order
exists, or compute something along the order, such as the rounds above.

It does not apply when the links have no direction. "x is joined to y" puts nothing before anything, and a
question about what can be reached, or about the fewest steps, is a walk from the lessons before this one. And
do not reach for `sorted`: it needs a rule for every pair of items, and here most pairs have none.

Next, use it under the clock in the gym. alg56 (Course Schedule: Cycles and Topological Order) gives you the
rules as pairs of numbers; read carefully which of the two comes first. alg89 (Alien Dictionary) gives you no
rules at all: you have to find them in the data before you can order anything.
