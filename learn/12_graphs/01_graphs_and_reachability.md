+++
id = "graph1"
title = "Graphs: who is connected to whom"
minutes = 45
tier = "core"
requires = ["pyds3", "pyds4", "tree2"]
leads_to = ["alg55", "alg88"]
summary = "Store a network as a dict of neighbour lists and walk it with a stack and a seen set to find everything one node can reach."
+++

**After this lesson you can** store a network of things and links as a dict of neighbour lists, and walk it from
one node with a stack and a `seen` set to find everything that node can reach.

## Start with a guess

Three people pass news on. A talks to B, B talks to A and to C, and C talks to B. The loop below is the walk of
a tree with a stack, from the lesson on walking a tree: take the newest waiting item, handle it, add what it
leads to. Try the question before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
The dict `talks_to` stores, for each of three people, the list of people they talk to. The loop takes the last
name off the list `waiting`, appends it to `order` and adds everyone that person talks to. It is cut off after
six names. What does the program print?

```python
talks_to = {"A": ["B"], "B": ["A", "C"], "C": ["B"]}
waiting = ["A"]
order = []
while waiting and len(order) < 6:
    person = waiting.pop()
    order.append(person)
    for other in talks_to[person]:
        waiting.append(other)
print("".join(order))
```

A is taken and adds B. B is taken and adds A and C. C is taken and adds B again, B adds A and C again, and so
it goes on. Without the cut-off after six names the loop would never end. In a tree this loop was safe, because
a node led only down to its children. Here B also leads back to A, where the news came from. The walk needs a
memory of where it has been, and that memory is the subject of this lesson.
:::

## Nodes and edges

A **graph** is a set of things, called **nodes**, and a set of links between pairs of them, called **edges**.
Two nodes joined by an edge are **neighbours**.

- In an **undirected** graph an edge works both ways. Friendships are an example: if A is a friend of B, then B
  is a friend of A. So are two-way roads between towns and cables between computers.
- In a **directed** graph every edge points one way. "A follows B" on a social network says nothing about B
  following A. One-way streets and "this course must be taken before that one" are directed too.

```text
    undirected: who is friends with whom            directed: who follows whom

        A --- B                                         A ---> B
        |     |                                         ^      |
        C --- D --- E        F --- G                    |      v
                                                        C <--- D
```

A **path** is a row of nodes in which each one is a neighbour of the one before: A, C, D, E is a path from A to
E in the left drawing. A path that comes back to the node it started from without using an edge twice is a
**cycle**: A, B, D, C and back to A.

A tree is a graph too, of a special kind: it is in one piece and it has no cycle, so there is exactly one path
between any two of its nodes. The trees of the earlier lessons also kept their edges in one direction only,
from a node down to its children. That is why their walks never met a node twice. A graph in general promises
none of this. D can be reached from A through B and through C. F cannot be reached from A at all. An
undirected edge leads back as well as forth. And no node is "the root": a walk may start anywhere.

## Storing a graph: the adjacency list

A program asks a graph one question again and again: "who are the neighbours of this node?" The usual way to
store a graph makes that question one lookup. It is a dict from each node to the list of its neighbours, called
an **adjacency list** ("adjacent" means "next to"). The undirected graph of the drawing:

```python
adj = {
    "A": ["B", "C"],
    "B": ["A", "D"],
    "C": ["A", "D"],
    "D": ["B", "C", "E"],
    "E": ["D"],
    "F": ["G"],
    "G": ["F"],
}
```

Every edge is stored twice: the edge between A and B appears in `adj["A"]` and in `adj["B"]`. With V nodes and
E edges (V for "vertex", the other word for node) the dict takes O(V + E) memory.

A problem rarely hands you this dict. It hands you the nodes and a list of edges, and the first lines of your
solution build the dict:

```python run
def build(nodes, edges):
    adj = {}
    for node in nodes:
        adj[node] = []            # every node gets an entry, also a node without edges
    for u, v in edges:
        adj[u].append(v)          # from u you can get to v
        adj[v].append(u)          # and back: an undirected edge is entered in both directions
    return adj

adj = build(["A", "B", "C", "D"], [("A", "B"), ("A", "C"), ("C", "D")])
for node in adj:
    print(node, adj[node])
```

Run it. Then delete the line marked "and back" and run it again: B and D are left with empty lists, so a walk
that starts at D would find nobody. Entering an undirected edge once is the classic bug of graph code, and no
error message points to it. For a directed graph, on the other hand, entering an edge once is exactly right:
an edge from `u` to `v` goes under `u` only.

When the nodes are numbered 0 to n - 1, a list of lists does the same job, with the index as the node:
`adj = [[] for _ in range(n)]`, and then `adj[u].append(v)` as before. (Not `[[]] * n`: that is one list tied to
n positions, as the lesson "Change it, or make a new one?" showed.)

::: quiz
The pairs in `edges` are friendships, so the graph is undirected. A walk that reads the neighbours of each
person from `adj` starts at person 3. Whom does it reach?

```python
edges = [(0, 1), (1, 2), (2, 3)]
adj = {0: [], 1: [], 2: [], 3: []}
for u, v in edges:
    adj[u].append(v)
```

- [ ] All four: 3 is a friend of 2, 2 of 1, and 1 of 0 :: That is true of the friendships, but the walk can only read the dict. Look at what the loop stored under the key 3.
- [ ] Persons 3 and 2, because the pair (2, 3) is in the list :: The pair (2, 3) was stored as a 3 in the list `adj[2]`. Nothing was ever appended to `adj[3]`.
- [x] Only person 3 :: Right. Each pair was entered under its first node only, so `adj[3]` is still empty and the walk has nowhere to go. The loop needs a second line, `adj[v].append(u)`.
- [ ] Nobody: `adj[3]` raises a KeyError :: Every node was given an entry before the loop, so no lookup fails. The program runs and gives a wrong answer without any complaint.
:::

## The walk: a stack and a set of what has been seen

A rumour starts with A. Everybody who hears it tells all their friends. **Who hears the rumour?** In graph
words: which nodes can be reached from A?

The walk of a tree with a stack almost does it. The opening question showed what is missing: a memory that
stops the walk from adding a node it has added before. That memory is a set, called `seen`.

1. **Start.** Put the start node on the stack and into `seen`.
2. **Take a node** off the stack.
3. **Look at each neighbour.** If it is not in `seen`: mark it (add it to `seen`) and put it on the stack.
4. **Repeat** until the stack is empty. Then `seen` holds every node that can be reached.

```python
def reachable(adj, start):
    seen = {start}                    # 1. start: marked, and on the stack
    stack = [start]
    while stack:                      # 4. repeat until nothing waits
        node = stack.pop()            # 2. take a node
        for nb in adj[node]:          # 3. look at each neighbour
            if nb not in seen:
                seen.add(nb)          #    new: mark it
                stack.append(nb)      #    and put it on the stack
    return seen
```

On the graph of the drawing, from A, one row per node taken:

| node taken | its neighbours | new: marked and added | stack afterwards (top on the right) | `seen` afterwards |
|---|---|---|---|---|
| A | B, C | B, C | B C | A B C |
| C | A, D | D | B D | A B C D |
| D | B, C, E | E | B E | A B C D E |
| E | D | | B | A B C D E |
| B | A, D | | empty | A B C D E |

Read the row of D. Its neighbour C has been taken already, and its neighbour B is still waiting on the stack.
Both are in `seen`, so neither is added again. F and G never get into `seen`: no edge leads to them from A's
part of the graph.

The one set answers several questions about the start node. Who hears the rumour: `seen`. How many people hear
it: `len(seen)`. Can a message get from A to F: `"F" in seen`, or stop the walk and answer yes at the moment F
is taken off the stack.

This walk is called a **depth-first search**, DFS for short: the stack always goes on from the newest node, so
the walk runs along one path as far as it can before it returns to nodes that have waited longer.

Now step through it on another graph. The filled nodes are in `seen`, the outlined ones wait on the stack, and
the names `node` and `nb` are written under the nodes they hold.

::: trace graph=adj shade=adj[seen,stack] mark=adj[node,nb]
Watch the test `if nb not in seen`. It is asked for every neighbour, and it says no for a node that is already
in `seen`, whether that node has been taken or is still waiting.

```python
adj = {
    "A": ["B", "C"],
    "B": ["A", "C", "D"],
    "C": ["A", "B", "E"],
    "D": ["B"],
    "E": ["C", "F"],
    "F": ["E"],
    "G": [],
}
seen = {"A"}
stack = ["A"]
while stack:
    node = stack.pop()  #? node
    for nb in adj[node]:
        if nb not in seen:  #? nb not in seen
            seen.add(nb)
            stack.append(nb)
print(sorted(seen))
```

When C was taken, its neighbour B was still waiting on the stack. B was in `seen` already, so it was not added
a second time: every node gets onto the stack once. B was the first node found and the last but one to be
taken, because a stack hands out the newest node first. G was never filled: no edge leads to it.
:::

Now do the walk yourself.

::: hand show=adj,taken graph=adj shade=adj[taken,waiting]
Walk this graph depth first, starting at A, with a stack and a set of the nodes seen. A is marked as seen and
put on the stack. Then, again and again: take the node that was put on the stack last, and look at its
neighbours in alphabetical order; every neighbour that has not been marked yet is marked and put on the stack.
Click the nodes in the order in which they are taken off the stack, starting with A. Filled nodes have been
taken, outlined nodes are waiting on the stack. Press Done when the stack is empty.

```python
adj = {
    "A": ["B", "D"],
    "B": ["A", "C", "E"],
    "C": ["B"],
    "D": ["A", "E", "F"],
    "E": ["B", "D", "G"],
    "F": ["D"],
    "G": ["E"],
}
seen = {"A"}
waiting = ["A"]
taken = []
while waiting:
    node = waiting.pop()  #! pick adj[waiting[-1]]
    taken.append(node)
    for nb in adj[node]:
        if nb not in seen:
            seen.add(nb)
            waiting.append(nb)
```

B was found in the very first round and had to wait until the walk had finished everything it found beyond D.
When E was taken, its neighbour B was not added again: it was marked already. And when B was taken at last, it
still had a new neighbour, C.
:::

## Why a node is marked when it is added

There are two moments at which a node could be marked: when it is put on the stack, or later, when it is taken
off. The walk above uses the first. The program below uses the second, and counts how often it puts something
on the stack.

::: predict
This walk marks a node when it is **taken off** the stack, not when it is put on. The graph is a triangle: A,
B and C are all neighbours of each other. `pushes` counts how many times a node is put on the stack. What does
the program print?

```python
adj = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"]}
stack = ["A"]
seen = set()
pushes = 1
while stack:
    node = stack.pop()
    if node in seen:
        continue
    seen.add(node)
    for nb in adj[node]:
        if nb not in seen:
            stack.append(nb)
            pushes += 1
print(pushes, len(seen))
```

A is taken and marked, and puts B and C on the stack. C is taken and marked. Its neighbour B is on the stack
but not marked yet, so C puts B on the stack a second time: four pushes for three nodes. The result is still
right, thanks to the extra test after `pop()`, which throws the second B away. But nothing stops a node from
being added once for every edge that leads to it, so in a graph with many edges the stack can grow to the
number of edges, far beyond the number of nodes.
:::

Marking a node at the moment it goes onto the stack means: "this node is taken care of, nobody needs to add it
again". Every node then gets onto the stack once, the stack never holds more than V nodes, and no test is
needed after `pop()`.

## The same walk as a recursion

The walk can also be written as a function that calls itself, as the depth-first walk of a tree was:

```python
def visit(adj, node, seen):
    seen.add(node)                    # mark the node on arrival
    for nb in adj[node]:
        if nb not in seen:
            visit(adj, nb, seen)      # the calls that wait are the stack
```

Called as `visit(adj, "A", seen)` with an empty set, it fills `seen` like the loop did. It is the shortest
form, and fine for a small graph. Its price is the depth: the calls that wait can be as many as the longest
path the walk follows. A chain of 5 000 nodes means 5 000 calls waiting inside each other, and Python stops at
about 1 000 with `RecursionError`, as the lesson on the call stack showed. When the input may be large, write
the loop with a stack of your own.

## What the walk costs

- **Time: O(V + E).** Every node is put on the stack at most once, so it is taken off at most once: up to V
  rounds of the outer loop. When a node is taken, its list of neighbours is read once. All those lists together
  hold every edge twice in an undirected graph (once from each end) and once in a directed graph. So the inner
  loop runs at most 2E or E times in total, however the edges are spread over the nodes.
- **Space: O(V)** for `seen` and the stack, next to the O(V + E) of the adjacency list itself.

Say it like this in an interview: "every node is handled once and every edge is looked at once or twice, so
the walk is linear in the size of the graph".

::: quiz
A graph has 1 000 nodes and 5 000 undirected edges. It is stored as an adjacency list in which every edge is
entered in both directions, and every node can be reached from `start`. How often does the walk below run the
test `if nb not in seen`?

```python
seen = {start}
stack = [start]
while stack:
    node = stack.pop()
    for nb in adj[node]:
        if nb not in seen:
            seen.add(nb)
            stack.append(nb)
```

- [ ] 1 000 times: once for every node :: That is how often `stack.pop()` runs. The test sits in the inner loop, which runs once for every entry in the list of the node that was taken.
- [ ] 5 000 times: once for every edge :: Each edge was entered twice, under each of its two ends, and both ends are taken off the stack at some point.
- [x] 10 000 times: every edge is looked at from both of its ends :: Right. Each of the 1 000 nodes is taken once and its whole list is read, and the lists together hold 2 × 5 000 entries. That is the E in O(V + E).
- [ ] About 1 000 000 times: every node is compared with every other node :: That would be the cost if the walk asked every pair of nodes "are you neighbours?". The adjacency list holds only the neighbours that exist, and the walk reads nothing else.
:::

## One walk finds one part of the graph

Everything the walk reaches from A, and nothing else, is the **connected component** of A: the part of the
graph that A belongs to. The graph in the first drawing has two components, the five nodes around A and the
pair F and G. A graph in one piece has a single component.

One walk marks exactly one component. Whatever is still unmarked afterwards belongs to some other component.
See it happen on a graph in several pieces.

::: hand show=adj,starts graph=adj shade=adj[seen]
This graph is in several separate parts (connected components). Go through the nodes in alphabetical order,
from A to I. Whenever you come to a node that is not filled yet, click it: a walk then starts from that node
and fills every node it can reach. Skip the nodes that are filled already. Press Done when every node is
filled.

```python
adj = {
    "A": ["D", "E"],
    "B": ["C"],
    "C": ["B"],
    "D": ["A", "E"],
    "E": ["A", "D"],
    "F": [],
    "G": ["H", "I"],
    "H": ["G"],
    "I": ["G"],
}
seen = set()
starts = []
for start in adj:
    if start in seen:
        continue
    starts.append(start)  #! pick adj[start]
    seen.add(start)
    stack = [start]
    while stack:
        node = stack.pop()
        for nb in adj[node]:
            if nb not in seen:
                seen.add(nb)
                stack.append(nb)
```

Four clicks, so the graph has four connected components. The walk from A filled D and E as well, which is why
you passed over them. F has no edge at all and is a component on its own.
:::

## A dict that remembers more than "seen"

`seen` answers one question about a node: has it been found? Often you want to keep something more about every
node that was found. Then a dict can do both jobs: its keys are the nodes found so far, so `nb not in came_from`
is the old test, and its values hold whatever you need. A useful thing to hold is the node from which each node
was reached:

```python
def walk_from(adj, start):
    came_from = {start: None}             # the start was reached from nowhere
    stack = [start]
    while stack:
        node = stack.pop()
        for nb in adj[node]:
            if nb not in came_from:       # the keys are the nodes seen so far
                came_from[nb] = node      # mark it, and remember who led here
                stack.append(nb)
    return came_from
```

From any node that was reached you can now follow `came_from` back, step by step, until you arrive at the
start: that is a path between the two, read backwards.

::: predict
`came_from` stores, for every node the walk finds, the node from which it was found. The last loop follows
those entries back from node 4. What does the program print?

```python
adj = {1: [2, 3], 2: [1, 4], 3: [1, 4, 5], 4: [2, 3], 5: [3, 6], 6: [5]}
came_from = {1: None}
stack = [1]
while stack:
    node = stack.pop()
    for nb in adj[node]:
        if nb not in came_from:
            came_from[nb] = node
            stack.append(nb)
path = []
node = 4
while node is not None:
    path.append(node)
    node = came_from[node]
print(path)
```

Node 1 puts 2 and 3 on the stack, and 3 is taken first because it was added last. Node 3 finds 4, so
`came_from[4]` is 3. When 2 is taken later, 4 is a key of the dict already and its entry is not overwritten.
Going back from 4 gives 4, then 3, then 1. The walk found a path from 1 to 4, not the only one and not
necessarily the shortest one: which path it finds depends on the order in which nodes leave the stack. Finding
the path with the fewest steps takes a different walk, in the lesson on breadth-first search.
:::

::: note When the nodes are objects
A graph can also be made of node objects, each with a field that holds the list of its neighbours, like the
nodes of a linked list or a tree. The walk does not change: where this lesson writes `adj[node]`, such a graph
reads the list inside the node. Objects of a plain class, like the node classes of this course, can be put into
a set and used as dict keys: each object counts as its own key, whatever its fields hold.
:::

::: note Coming from Java or C++
The adjacency list is your `Map<Integer, List<Integer>>` or `vector<vector<int>>`. Two Python points: `adj[u]`
raises `KeyError` for a node that has no entry, so give every node an empty list first (or use a
`defaultdict(list)`); and a recursive walk that is fine in Java or C++ runs into Python's limit of about 1 000
waiting calls on a long chain, so prefer the loop with a list as the stack.
:::

## Your turn

::: arrange
Build the recursive walk so that it also counts: `count_from` returns how many nodes can be reached from `node`,
the node itself included. As in a tree, a call returns 1 for its own node plus what its calls return.

```python
def count_from(adj, node, seen):
    seen.add(node)
    total = 1
    for nb in adj[node]:
        if nb not in seen:
            total += count_from(adj, nb, seen)
    return total

adj = {1: [2, 3], 2: [1, 3], 3: [1, 2], 4: [5], 5: [4]}
print(count_from(adj, 1, set()), count_from(adj, 4, set()))
```
:::

::: exercise lgraph01 complete
The walk is written for you, on a graph of one-way streets. Fill in the line that enters a street in the
adjacency list, and the three lines of step 3.
:::

::: exercise lgraph02 write
Now the whole thing on your own: build the adjacency list from a list of roads, then walk. Decide first where
in the walk a closed junction has to be turned away.
:::

::: explain
The walk of a tree with a stack needed no `seen` set. Why does the walk of a graph need one? And why does it
mark a node at the moment the node is put on the stack, not when the node is taken off?
---
In a tree a node leads only to its children, so the walk never comes back to a node. In a graph an edge also
leads back to where the walk came from, and a cycle leads round to a node again, so without a memory the walk
would add the same nodes for ever. Marking a node when it is put on the stack says "this one is taken care of":
a node that is still waiting is not added a second time, so every node is on the stack once, the stack holds at
most V nodes, and the walk costs O(V + E).
:::

## How to recognise it

Reach for a graph when a problem is about things and links between pairs of them: friends, roads, cables,
flights, "depends on", "can be turned into". Draw a few nodes and edges, decide whether the edges have a
direction, and build the adjacency list. The words "connected", "linked", "can reach", "is there a way from",
"network" and "group" then point to the walk of this lesson: one start node, a stack, and a `seen` set.

It is not the right walk when the question is how **few** steps lead from one node to another. A stack runs
down one path first, so it tells you whether a node can be reached, not how near it is. That is the lesson on
breadth-first search.

Next, in the gym: alg88 (Connected Components and Graph Valid Tree) asks two questions about a whole graph
that are built on this walk, and alg55 (Clone a Graph) walks a graph of node objects in which the memory has
to hold more than a yes or a no for each node.
