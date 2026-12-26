+++
id = "graph3"
title = "Breadth-first search: the fewest steps"
minutes = 45
tier = "core"
requires = ["graph2", "stk3"]
leads_to = ["alg57", "alg58", "alg61"]
summary = "Find the fewest steps between two nodes with a queue: from one start or several, with the path itself, even when the graph is only a rule."
+++

**After this lesson you can** find the fewest steps from one node of a graph to another with a queue, say why
no path can be shorter, hand back the path itself, start from several nodes at once, and search a graph that
exists only as a rule for making neighbours.

## Start with a guess

Try the question below before you read on. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
`adj` is a graph: a dict from each node to the list of its neighbours. The loop walks it from `A` with a stack
and writes down, for every node, how many edges the walk used to get there. Work out what it prints.

```python
adj = {
    "A": ["C", "B"],
    "B": ["A", "D"],
    "C": ["A", "E"],
    "D": ["B", "E"],
    "E": ["C", "D"],
}
steps = {"A": 0}
stack = ["A"]
while stack:
    node = stack.pop()
    for nb in adj[node]:
        if nb not in steps:
            steps[nb] = steps[node] + 1
            stack.append(nb)
print(steps["E"])
```

The walk pops `A` and pushes `C` and `B`. `B` is on top, so the walk goes on from `B` to `D`, and from `D` it
reaches `E` with three edges behind it: A, B, D, E. When `C` is popped at last, `E` has its number already. If
you answered 2, you found the better path, A, C, E, which this walk never takes. A walk with a stack tells you
**whether** a node can be reached. The path it happens to use may be a long way round.
:::

## A stack runs ahead, a queue goes ring by ring

Here is the graph of the opening question:

```text
      A
     / \
    B   C
    |   |
    D---E
```

Many questions about graphs ask for the fewest steps: the fewest stops between two stations, the fewest
introductions between two people, the fewest moves that solve a puzzle. The number of edges on a shortest path
between two nodes is called their **distance**. The distance from `A` to `E` is 2.

A stack hands back the node that was added last. So the depth-first walk of the lesson on graphs runs ahead
along one path before it has looked at the nodes close to the start, and it reached `E` the long way round.

The cure is one change: take the node that has waited **longest**. First come, first served is a queue. You
have met this walk on a tree, in the lesson on walking a tree: the level-by-level walk took the root, then its
children, then their children. On a graph the levels are the distances. The walk takes the start, then every
node one edge away, then every node two edges away, like rings round the start. It is called **breadth-first
search**, or BFS.

A reminder from the lesson on queues: a `collections.deque` is Python's queue. `append(x)` adds at the back and
`popleft()` removes from the front, both in O(1).

The walk must also remember which nodes it has met, as the depth-first walk did with its `seen` set. Here a
dict does that and one thing more: `dist[node]` is the distance of `node` from the start, and a node that is a
key of `dist` has been met.

1. **Give the start the distance 0 and put it in the queue.**
2. **Take a node from the front.**
3. **Give each neighbour that has no distance yet the node's distance plus 1, and put it at the back.**
4. **Repeat until the queue is empty.**

```python
from collections import deque

def distances(adj, start):
    dist = {start: 0}                        # 1. the start has distance 0
    queue = deque([start])                   #    and waits in the queue
    while queue:                             # 4. repeat until the queue is empty
        node = queue.popleft()               # 2. take a node from the front
        for nb in adj[node]:
            if nb not in dist:               # 3. a neighbour without a distance:
                dist[nb] = dist[node] + 1    #    one more than the node,
                queue.append(nb)             #    and to the back of the queue
    return dist
```

A node gets its distance in step 3, at the moment it joins the queue, and never again. That is the rule "mark a
node when you add it" of the depth-first walk: no node can be in the queue twice.

On the graph above, from `A`, one row per round:

| node taken | its distance | neighbours that get a distance | queue afterwards (front on the left) |
|---|---|---|---|
| A | 0 | C and B get 1 | C B |
| C | 1 | E gets 2 | B E |
| B | 1 | D gets 2 | E D |
| E | 2 | none: C and D have one | D |
| D | 2 | none | empty |

`E` gets the 2 it deserves. Step through the same loop on a graph of six nodes. The drawing writes `dist` as a
small number on each node and shows which nodes have a distance and which of them still wait in the queue.

::: trace graph=adj values=adj[dist] shade=adj[dist,queue] queue=queue mark=adj[node,nb]
Watch the numbers spread from `A`, row by row. The view asks which node leaves the queue, and which distance a
neighbour gets.

```python
from collections import deque

adj = {
    "A": ["B", "C"],
    "B": ["A", "D"],
    "C": ["A", "D", "E"],
    "D": ["B", "C", "F"],
    "E": ["C"],
    "F": ["D"],
}
dist = {"A": 0}
queue = deque(["A"])
while queue:
    node = queue.popleft()  #? node
    for nb in adj[node]:
        if nb not in dist:
            dist[nb] = dist[node] + 1  #? dist[nb]
            queue.append(nb)
print(dist)
```

`D` got its 2 from `B`. When `C` looked at `D` a moment later, `D` had a distance, and nothing happened. The
nodes left the queue in the order of their distances: 0, then 1 and 1, then 2 and 2, then 3.
:::

Now you are the queue.

::: hand show=adj,order graph=adj values=adj[dist]
Do a breadth-first search from `D` by hand. Click the nodes in the order in which they are **taken from the
queue**, starting with `D`. The rule: always take the node that has waited longest, and when a node is taken,
its neighbours that have no number yet join the queue in alphabetical order. The drawing writes the distance
on a node when it joins the queue. Press Done when the queue is empty.

```python
from collections import deque

adj = {
    "D": ["F", "B"],
    "F": ["A", "D", "E"],
    "B": ["D", "E", "G"],
    "A": ["C", "F"],
    "E": ["B", "C", "F"],
    "G": ["B"],
    "C": ["A", "E"],
}
dist = {"D": 0}
order = []
queue = deque(["D"])
while queue:
    node = queue.popleft()  #! pick adj[queue[0]]
    order.append(node)
    for nb in sorted(adj[node]):
        if nb not in dist:
            dist[nb] = dist[node] + 1
            queue.append(nb)
```

`B` was taken before `F`, so the neighbours of `B` joined the queue first: `E` and `G` came out before `A`,
although `A` stands further left. The order inside one ring is the order of arrival. `C` got its 3 from `E`,
the first of its two neighbours to be taken.
:::

## Why the first arrival is by a shortest path

Look at the queue column of the table again, and at the distances of the nodes in it. They never fall from the
front to the back, and they differ by at most 1: a node taken with distance d puts its neighbours in with d + 1,
behind every node that is still waiting with d. So **every node of distance d leaves the queue before the first
node of distance d + 1 does**.

Now follow the rings outwards:

- The neighbours of the start are 1 edge away, and they get the number 1 while the start is handled.
- A node that is 2 edges away is a neighbour of some node that is 1 edge away. All of those are handled before
  any node with a larger number, so it gets the number 2 from the first of them. It cannot get a 1: that is
  handed out only by the start, and it is not a neighbour of the start.
- The same argument takes you from 2 to 3, and on to every distance.

So the first time the search meets a node, it has come by a path that no other path can beat, and that is why
`dist` is never corrected. The depth-first walk has no such order: it may take a node that is far from the
start while nodes close to the start are still waiting, as it did in the opening question.

::: quiz
A breadth-first search from a node `S` takes a node with distance 4 from the front of its queue. At that
moment, what is certain about the nodes that are still waiting in the queue?

- [ ] They all have distance 4 :: Some nodes of distance 4 have been handled already, and they put their new neighbours into the queue. Which distance did those neighbours get?
- [x] Each of them has distance 4 or 5 :: Right. Everything with 3 or less has left the queue. Nodes with 4 are still waiting, and behind them the nodes with 5 that earlier nodes of distance 4 added. A 6 can come only from a 5, and no 5 has been taken yet.
- [ ] They can have any distance from 4 upwards :: A node gets distance 6 only when a node of distance 5 is taken from the queue. Has any node of distance 5 been taken yet?
- [ ] Nothing is certain: it depends on the order of the neighbour lists :: The order of the lists decides which of two nodes of the same distance comes out first. It cannot change the distance of any node.
:::

## The same search on a grid

In the lesson on flood fill a grid was a graph: every open cell is a node, and its neighbours are the open cells
directly below it, above it, to its right and to its left. Breadth-first search asks a node only for its
neighbours, so it runs on a grid as it stands. The distance of a cell is the number of moves from the start
cell, and a wall can put two cells that lie side by side many moves apart. Try it by hand.

::: hand show=maze grid=maze
A breadth-first search starts at `S` and spreads through the open cells (`.`); `#` is a wall. Click the open
cells in the order in which the search reaches them: first the cells one move from `S`, then the cells two
moves away, and so on. The rule: always go on from the cell that was reached earliest, and from a cell look at
its neighbours in the order down, up, right, left. Every cell you click gets its distance written in. Press
Done when the search can reach no further cell.

```python
from collections import deque

maze = [
    ["S", ".", ".", "#", "."],
    [".", "#", ".", ".", "#"],
    [".", ".", ".", "#", "#"],
]
queue = deque([(0, 0, 0)])
while queue:
    r, c, d = queue.popleft()
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 5 and maze[nr][nc] == ".":
            maze[nr][nc] = d + 1  #! pick maze[nr][nc]
            queue.append((nr, nc, d + 1))
```

Two arms of the search met in the bottom row. The cell in the middle of that row got its 4 from the left, and
when the cell above it looked down a moment later, it found a number there and left it alone. The cell in the
top right corner never got a number: the walls cut it off, the queue ran empty, and the search was over. A cell
without a distance cannot be reached.
:::

## Stop at the goal, and say how you got there

Often only one node matters: the goal. Then the search may **stop as soon as the goal is taken from the
queue**, because its distance is final. If the queue runs empty first, the goal cannot be reached, and the
function has to say so. The usual signs are `None` or -1; a problem statement tells you which.

A distance is only a number, and a traveller wants the path. The lesson on graphs kept a dict for this,
`came_from`: whenever a node is met, the dict notes **which node it was reached from**, and following the notes
back from any node leads to the start. Filled by a walk with a stack, the notes gave some path. Filled by a
breadth-first search, they give a shortest one, because every node is met for the first time along a shortest
path.

```python
from collections import deque

def shortest_path(adj, start, goal):
    came_from = {start: None}                # also does the work of `seen`
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:                     # stop at the goal
            path = []
            while node is not None:          # follow the notes back to the start
                path.append(node)
                node = came_from[node]
            path.reverse()
            return path
        for nb in adj[node]:
            if nb not in came_from:
                came_from[nb] = node         # `nb` was reached from `node`
                queue.append(nb)
    return None                              # the queue ran empty: no path
```

On the graph of the opening question, `shortest_path(adj, "A", "E")` returns `['A', 'C', 'E']`. There may be
several shortest paths; the search returns the one it met first.

::: predict
A breadth-first search fills `came_from`: for every node, the node from which it was reached first. The last
loop follows those notes back from `F`. What does the program print?

```python
from collections import deque

adj = {"A": ["B", "D"], "B": ["A", "C"], "C": ["B", "F"], "D": ["A", "F"], "F": ["C", "D"]}
came_from = {"A": None}
queue = deque(["A"])
while queue:
    node = queue.popleft()
    for nb in adj[node]:
        if nb not in came_from:
            came_from[nb] = node
            queue.append(nb)
path = []
node = "F"
while node is not None:
    path.append(node)
    node = came_from[node]
print("".join(path[::-1]))
```

`A` puts `B` and `D` in the queue. `B` is taken first and reaches `C`. Then `D` is taken and reaches `F`, so
the note for `F` says `D`. When `C` is taken, `F` has its note, and it is not overwritten. Going back from `F`
gives F, D, A, and `path[::-1]` reads the list backwards. If you answered `ABCF`, you followed the first
neighbour each time, as a walk with a stack might. The queue reached `F` through `D`, one edge sooner.
:::

## Several starting points at once

A town has several fire stations. For every road junction, how far is the nearest station? You could run one
search from each station and keep, for every junction, the smallest of its numbers. That is right, and it costs
one whole search per station.

The lesson on flood fill had the answer to this kind of question: start one walk from all the special cells at
once. Here that means: **put every station in the queue before the loop begins, each with distance 0.**
Nothing else changes.

```python
from collections import deque

def to_nearest(adj, sources):
    dist = {s: 0 for s in sources}           # every source has distance 0
    queue = deque(sources)                   # and all of them wait in the queue
    while queue:
        node = queue.popleft()
        for nb in adj[node]:
            if nb not in dist:
                dist[nb] = dist[node] + 1
                queue.append(nb)
    return dist
```

The rings now grow round all the stations at the same pace, and a junction gets its number from the ring that
arrives first, which belongs to its nearest station.

```text
    A --- B --- C --- D            stations at A and G
          |           |
          E --- F --- G            to_nearest gives  B: 1   D: 1   F: 1   C: 2   E: 2
```

To see that this is an ordinary breadth-first search, imagine one extra node with an edge to every station. A
search from that node takes all the stations in its first round and then does what `to_nearest` does. Every
number is one too large, and that is the only difference.

::: quiz
A road map has 5 000 junctions, and 40 of them have a hospital. For every junction you need the number of road
sections to the nearest hospital. Which plan gives the right numbers with the least work?

- [ ] One breadth-first search from every junction, each stopping at the first hospital it meets :: The numbers are right, but that is up to 5 000 searches, and neighbouring junctions repeat almost the same work.
- [ ] One breadth-first search from each hospital, then for every junction the smallest of its 40 numbers :: The numbers are right, at the price of 40 walks over the whole map. Could the 40 searches share one queue?
- [x] One breadth-first search that starts with all 40 hospitals in the queue at distance 0 :: Right. The rings round all the hospitals grow together, each junction is reached first from its nearest hospital, and the map is walked once.
- [ ] One breadth-first search from any one hospital; the other hospitals are met on the way :: That gives every junction its distance to that one hospital. A junction next door to another hospital would get a number that is far too large.
:::

## A graph that is never stored

A grid was a graph that nobody wrote down: the neighbours of a cell were worked out from its position. The same
goes for things that have no position at all. The search asks one question, again and again: what are the
neighbours of this node? Anything that can answer that is a graph. A node is then usually called a **state**:
one arrangement of a puzzle, one position of a piece, one number. A rule turns a state into the states that are
one move away.

A worked example. *A display shows a whole number. Three keys change it: `+1`, `-1` and `x2`. The number may
never leave the range from 0 to `limit`. What is the smallest number of key presses that turns `a` into `b`?*

The states are the numbers from 0 to `limit`. The neighbours of `x` are `x + 1`, `x - 1` and `2 * x`, as far as
they stay in the range. Nobody stores these edges: the loop makes them at the moment it needs them.

```python
from collections import deque

def fewest_presses(a, b, limit):
    dist = {a: 0}
    queue = deque([a])
    while queue:
        x = queue.popleft()
        if x == b:
            return dist[x]
        for y in (x + 1, x - 1, 2 * x):              # the rule makes the neighbours
            if 0 <= y <= limit and y not in dist:    # legal, and not met before
                dist[y] = dist[x] + 1
                queue.append(y)
    return -1
```

From `a = 3` with `limit = 20`, the rings are:

| presses | numbers reached for the first time |
|---|---|
| 0 | 3 |
| 1 | 4, 2, 6 |
| 2 | 5, 8, 1, 7, 12 |
| 3 | 10, 9, 16, 0, 14, 13, 11 |

So `fewest_presses(3, 10, 20)` is 3, for example by 3, 4, 5, 10. Two things are new. The neighbours come from
a rule, with a test that throws out the illegal ones. And the memory has to be a dict or a set, because nobody
knows in advance which states will turn up.

::: predict
A frog sits on a row of stones numbered from 0 to `last`. With one jump it moves 3 stones forwards or 2 stones
back, and it may never leave the row. Trace it on paper, with the queue. What does the program print?

```python
from collections import deque

def fewest_jumps(start, goal, last):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x = queue.popleft()
        if x == goal:
            return dist[x]
        for y in (x + 3, x - 2):
            if 0 <= y <= last and y not in dist:
                dist[y] = dist[x] + 1
                queue.append(y)
    return -1

print(fewest_jumps(0, 2, 6), fewest_jumps(0, 2, 3))
```

With stones 0 to 6 the frog needs four jumps: 0, 3, 1, 4, 2. The search also tries 3 to 6 and 6 to 4, which
gets it no further. With stones 0 to 3 the frog can go from 0 to 3 and from 3 to 1, and from 1 both jumps leave
the row. The queue runs empty before stone 2 has been met, so the function returns -1.
:::

## What it costs

- **Time:** every node joins the queue at most once, because it gets a distance only once. When it is taken,
  its neighbour list is read once. For V nodes and E edges that is **O(V + E)**, the cost of the depth-first
  walk. Stopping at the goal saves time on average, not in the worst case.
- **Space:** the dict and the queue hold at most V nodes: **O(V)**.

For a graph that comes from a rule, V is the number of states that can turn up and E the number of moves
between them. The key puzzle has at most `limit + 1` states with three moves each: O(`limit`).

::: note Coming from Java or C++
`collections.deque` is the `ArrayDeque` or `std::queue` of this search, and `dist` plays the part of a
`HashMap` or of an `int[]` filled with -1. A state must be hashable to be a key of `dist`: use a tuple such as
`(row, column)` for a position, never a list. And do not use a list as the queue: `pop(0)` moves every other
item one place, and in the worst case that turns the search from O(V + E) into O(V² + E).
:::

## Your turn

::: arrange
Build the program that prints the nodes exactly two edges away from `A`.

```python
from collections import deque
adj = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "E"], "D": ["B"], "E": ["C"]}
dist = {"A": 0}
queue = deque(["A"])
while queue:
    node = queue.popleft()
    for nb in adj[node]:
        if nb not in dist:
            dist[nb] = dist[node] + 1
            queue.append(nb)
print([n for n in dist if dist[n] == 2])
```
:::

::: exercise lgraph05 complete
A search between two people, with the steps numbered. The loop is written for you. Fill in the early stop, the
three lines that handle a neighbour, and the answer for the case that the queue runs empty.
:::

::: exercise lgraph06 write
Now a search on a graph that nobody hands you. Decide first what a state is and which rule makes its
neighbours.
:::

::: explain
A walk with a stack and a walk with a queue both meet every node that can be reached from the start. Why is the
number that the walk with the queue writes on a node the fewest steps to it, and why can the number of the walk
with the stack be too large?
---
The queue hands out the nodes in the order in which they were met, so every node of distance d is handled
before any node of distance d + 1. A node that is d + 1 edges away is the neighbour of some node that is d edges
away, so it is met while those are handled and gets d + 1; it cannot be met earlier, and it is never met later.
The stack takes the newest node, so it follows one path far away from the start while nodes close to the start
still wait. It can then reach a node along that long path first, and the number is never corrected.
:::

## How to recognise it

Reach for breadth-first search when a problem asks for **the fewest** of something that comes in equal steps:
the fewest moves, stops, changes or key presses, or "after how many rounds". "The nearest" is the same
question, and with several possible starting points it is one search with all of them in the queue. When no
graph is given, look for a state and a rule: what describes the situation completely, and what can one move
change?

It does not apply when the steps have different prices, such as minutes on a road or the fare of a flight. The
path with the fewest edges is then not the cheapest one. That needs a search that takes the cheapest waiting
node, not the oldest one, which is the lesson on weighted graphs. And when the question is only "can it be
reached?", any walk will do, and the walk with a stack is the shortest to write.

Next, use it under the clock in the gym. alg58 (Shortest Path in a Binary Matrix) is one search from corner to
corner of a grid in which a move may also go diagonally. alg57 (Rotting Oranges) starts from many cells at once.
alg61 (Word Ladder) hands you no graph at all: the nodes are words, and the work lies in finding the neighbours
of a word quickly.
