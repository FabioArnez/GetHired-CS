+++
id = "graph5"
title = "Weighted graphs: the cheapest route"
minutes = 45
tier = "deep"
requires = ["graph3", "pyds5"]
leads_to = ["alg59"]
summary = "Find the cheapest route in a graph whose edges have costs, with Dijkstra's algorithm and a heap."
+++

**After this lesson you can** say why breadth-first search gives wrong answers when edges have different
costs, run Dijkstra's algorithm by hand, write it with a heap of `(cost, node)` pairs, and explain why it
needs costs that are never negative.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
Four towns are joined by four roads. The number on a road is its toll, and every road can be driven in both
directions.

```text
    S ---2--- A
    |         |
    10        3
    |         |
    T ---1--- B
```

A breadth-first search from `S` finds the route to `T` that uses the fewest roads. Which route is that, and is
it the cheapest one?

- [ ] S, T with a toll of 10, and nothing is cheaper: breadth-first search finds shortest routes :: It finds the routes with the fewest edges. Add up the tolls along S, A, B, T and compare.
- [x] S, T with a toll of 10, but S, A, B, T costs only 6 :: Right. Breadth-first search counts roads, and one road is fewer than three. It never looks at the tolls, so it cannot notice that the long way round is cheaper.
- [ ] S, A, B, T with a toll of 6: the search takes the cheaper road at every town :: Breadth-first search does not look at the numbers at all. It meets `T` as a neighbour of `S`, one road away, long before it gets to `B`.
:::

## Edges with a cost

So far every edge of a graph counted the same: one step. On a road map the edges differ: a road has a length,
a toll, a travel time. A graph whose edges carry a number is a **weighted graph**, and the number is called
the **weight** or the **cost** of the edge. The cost of a route is the sum of the costs of its edges.

In code, every neighbour comes with the cost of the edge that leads to it. These are the four towns:

```python
roads = {
    "S": [("A", 2), ("T", 10)],
    "A": [("S", 2), ("B", 3)],
    "B": [("A", 3), ("T", 1)],
    "T": [("S", 10), ("B", 1)],
}
for nb, w in roads["S"]:        # nb is a neighbour of S, and w is the cost of the road to it
    print(nb, w)
```

The lesson on breadth-first search ended with a warning: its answer, the fewest edges, is the cheapest route
only when every edge costs the same. The opening question shows why. That search hands out the nodes in the
order of their number of edges from the start, and `T` is one edge from `S`. The queue knows nothing of costs.

What is needed is a search that hands out the nodes **in the order of their cost from the start**: the
cheapest waiting node, not the one that has waited longest. "The smallest, again and again, while new items
arrive" is the job of a heap.

## The idea: settle the cheapest node, relax its edges

The method is called **Dijkstra's algorithm**, after the Dutch computer scientist who published it (say
"DIKE-stra"). It keeps one number for every node and repeats two moves.

1. **Keep the best cost known so far for every node**: 0 for the start, and "nothing known" for all the
   others.
2. **Settle the unsettled node with the smallest known cost.** To settle a node is to declare its cost final.
3. **Relax the edges that leave it.** The route to a neighbour through the settled node costs the node's cost
   plus the cost of the edge. If that is less than the best cost known for the neighbour, write it down.
4. **Repeat** until the target is settled, or until no unsettled node has a known cost.

To **relax** an edge is to ask that one question: does this edge give the node at its end a cheaper route than
the best one known so far?

On the four towns, from `S` to `T`:

| settled | its cost | relaxations that improve a cost | best costs known afterwards |
|---|---|---|---|
| S | 0 | A: 0 + 2 = 2. T: 0 + 10 = 10 | A 2, T 10 |
| A | 2 | B: 2 + 3 = 5 | B 5, T 10 |
| B | 5 | T: 5 + 1 = 6, which is better than 10 | T 6 |
| T | 6 | the target is settled: stop | |

`T` had a cost from the first round on, but that 10 was only the best cost **known so far**. It was corrected
to 6 before `T` was settled. A breadth-first search never corrects a number. This search does, for as long as
a node is not settled.

In code, "nothing known" is written `float("inf")`. That is Python's infinity: a number that is larger than
every other number, so that any real cost beats it.

::: predict
A search for cheapest routes has settled the node `B` with the cost 1. The dict `best` holds the best cost
known so far for every node, and `float("inf")`, infinity, stands for "no route known yet". The loop relaxes
the three edges that leave `B`. What does the program print?

```python
best = {"S": 0, "A": 4, "B": 1, "C": float("inf")}
cost = 1
for nb, w in [("S", 1), ("A", 2), ("C", 5)]:
    if cost + w < best[nb]:
        best[nb] = cost + w
print(best["S"], best["A"], best["C"])
```

Going back to `S` through `B` would cost 1 + 1 = 2, which does not beat 0, so nothing changes there. `A` was
known at 4, and through `B` it costs 1 + 2 = 3: corrected. `C` had no route at all, and every number is
smaller than infinity: 6. If you kept the 4 for `A`, you treated the first cost of a node as final, which is
right for breadth-first search and wrong here.
:::

## The code: a heap of (cost, node) pairs

Step 2 asks for the unsettled node with the smallest known cost, again and again, while step 3 keeps producing
new costs. A reminder from the lesson on heaps: `heapq.heappush(heap, x)` adds an item and
`heapq.heappop(heap)` removes and returns the smallest one, each in O(log n), and tuples are compared by
their first elements first. So a heap of `(cost, node)` pairs hands over the pair with the smallest cost.

One thing a heap cannot do: change an entry that is somewhere inside it. So when step 3 finds a cheaper route
to a node that has an entry in the heap already, the code pushes a **second** entry with the better cost and
leaves the old one where it is. The better entry comes out first, and the node is settled. When the old entry
comes out later, its node is settled already. Such an entry is called **stale**, and it is thrown away.

```python run
import heapq

def cheapest(roads, start, target):
    best = {town: float("inf") for town in roads}    # 1. the best cost known so far for every node
    best[start] = 0
    done = set()                                     #    the settled nodes
    heap = [(0, start)]                              #    (known cost, node) pairs
    while heap:
        cost, node = heapq.heappop(heap)             # 2. the smallest known cost comes out first
        if node in done:
            continue                                 #    a stale entry: skip it
        done.add(node)                               #    settle the node
        if node == target:
            return cost                              #    settled means final: stop here
        for nb, w in roads[node]:                    # 3. relax the edges that leave it
            if cost + w < best[nb]:
                best[nb] = cost + w
                heapq.heappush(heap, (cost + w, nb))
    return None                                      # the heap ran empty: no route to the target

roads = {
    "S": [("A", 2), ("T", 10)],
    "A": [("S", 2), ("B", 3)],
    "B": [("A", 3), ("T", 1)],
    "T": [("S", 10), ("B", 1)],
}
print(cheapest(roads, "S", "T"))
```

Run it on the four towns: it prints 6. Then lower the toll of the direct road from 10 to 5, in the list of `S`
and in the list of `T`, and run it again: now the direct road wins.

The first line of the function gives every node of the graph the cost infinity, so every node must be a key
of `roads`, with an empty list if no edge leaves it.

Step through it on five nodes. The edges of this graph are one-way: `roads["S"]` lists the edges that leave
`S`. The drawing writes `best` on the nodes, with ∞ for "nothing known". It fills the nodes that are settled
and outlines the nodes that have an entry in the heap.

::: trace graph=roads values=roads[best] shade=roads[done,heap] mark=roads[node,nb] hide=best,done
Watch the numbers on `A` and on `T`: each of them is corrected once. The view asks which node comes off the
heap, and what a relaxation writes.

```python
import heapq

roads = {
    "S": [("A", 4), ("B", 1)],
    "A": [("T", 5)],
    "B": [("A", 2), ("C", 5)],
    "C": [("T", 1)],
    "T": [],
}
best = {town: float("inf") for town in roads}
best["S"] = 0
done = set()
heap = [(0, "S")]
while heap:
    cost, node = heapq.heappop(heap)  #? node
    if node in done:
        continue
    done.add(node)
    if node == "T":
        break
    for nb, w in roads[node]:
        if cost + w < best[nb]:
            best[nb] = cost + w  #? best[nb]
            heapq.heappush(heap, (cost + w, nb))
print(best["T"])
```

`A` was first known at 4 and was corrected to 3 by way of `B`, so the heap held two entries for it.
`(3, 'A')` came out first and settled `A`. `(4, 'A')` came out straight after it and was skipped: stale. `T`
was known at 8 and corrected to 7 by way of `C`. The search stopped when `T` was settled, with the stale
`(8, 'T')` still in the heap. The nodes were settled in the order of their costs: 0, 1, 3, 6, 7.
:::

Now you are the heap.

::: hand show=roads graph=roads values=roads[final] shade=roads[final]
Run Dijkstra's algorithm by hand on this map, from `S`. The number on a road is its cost, and every road can
be used in both directions. A settled node is filled and shows its final cost; the other nodes show nothing.
For every node that is not settled and has a road to a settled node, work out what it costs to reach it
through a settled neighbour: the cost of that neighbour plus the cost of the road, and the smallest such sum
if it has several settled neighbours. Then click the node with the smallest cost to settle it. Start by
clicking `S`, whose cost is 0. No two nodes ever tie on this map. Press Done when all six nodes are settled.

```python
import heapq

roads = {
    "S": [("A", 6), ("B", 2)],
    "A": [("S", 6), ("B", 3), ("C", 2)],
    "B": [("S", 2), ("A", 3), ("D", 4)],
    "C": [("A", 2), ("D", 3), ("E", 2)],
    "D": [("B", 4), ("C", 3), ("E", 4)],
    "E": [("C", 2), ("D", 4)],
}
final = {}
heap = [(0, "S")]
while heap:
    cost, node = heapq.heappop(heap)
    if node in final:
        continue
    final[node] = cost  #! pick roads[node]
    for nb, w in roads[node]:
        if nb not in final:
            heapq.heappush(heap, (cost + w, nb))
```

The order was S, B, A, D, C, E, with the costs 0, 2, 5, 6, 7, 9: they never fall. `A` is a neighbour of `S`,
but that road costs 6, and the way round through `B` costs 5. After `A` you had to choose between `C`, at the
end of a road that costs 2, and `D`, at the end of a road that costs 4. `D` was right: what counts is the cost
from the start, 6 against 7, not the cost of the last road. And `E` was known at 10 through `D` before `C`
brought it down to 9.
:::

::: quiz
A colleague shortens a search for the cheapest route with a heap: their version returns the cost of the target
as soon as the target gets its first cost, at the moment an edge that leads to it is relaxed. The correct
version waits until the target is taken from the heap. On these roads, which can be used in both directions,
what does the shortened version return for the route from `S` to `T`?

```text
    S ---2--- A
    |         |
    10        3
    |         |
    T ---1--- B
```

- [ ] 6, the cheapest cost: the first cost that a node gets is its final one :: That holds for breadth-first search, where the first visit comes by a shortest route. Here the first cost is only the best one known so far.
- [x] 10: `T` gets that cost while `S` is settled, and the correction to 6 would come later :: Right. Relaxing the road from `S` to `T` writes 10 on `T`. The route through `A` and `B` is found two rounds later. A cost is final when its node is settled, not when it is first written.
- [ ] 2: the search follows the cheapest road out of `S` :: 2 is the cost of reaching `A`. The question is which number `T` gets first, and `T` is a neighbour of `S`.
:::

## Why a settled cost is final, and when it is not

Step 2 makes a strong claim: the smallest known cost among the unsettled nodes may be declared final while
other nodes are still waiting. Here is why. Call that node X and its known cost c.

- Any route from the start to X begins among the settled nodes and has to leave them at some point. Call the
  first unsettled node on the route Y. It may be X itself.
- As far as Y, the route costs at least the best cost known for Y, because every edge that leads from a
  settled node to Y has been relaxed. And that known cost is at least c, because X has the smallest one.
- From Y the route goes on to X over more edges, and **edges only add cost**.

So no route to X costs less than c. It also follows that the nodes are settled in the order of their costs,
as you saw twice.

The argument rests on the words "edges only add cost". The next question takes them away.

::: predict
One road of this graph has a negative cost: using the road from `B` to `A` pays 4 back. The program searches
for the cheapest route from `S` to `A` and stops when `A` is settled. What does it print?

```python
import heapq

roads = {"S": [("A", 2), ("B", 5)], "A": [], "B": [("A", -4)]}
best = {"S": 0, "A": float("inf"), "B": float("inf")}
done = set()
heap = [(0, "S")]
while "A" not in done:
    cost, node = heapq.heappop(heap)
    if node in done:
        continue
    done.add(node)
    for nb, w in roads[node]:
        if cost + w < best[nb]:
            best[nb] = cost + w
            heapq.heappush(heap, (cost + w, nb))
print(cost)
```

Settling `S` writes 2 on `A` and 5 on `B`. The smaller one comes off the heap first, so `A` is settled with
the cost 2 and the program stops. But the route S, B, A costs 5 - 4 = 1. The search never looked at it: `B`
seemed more expensive than `A`, and with costs that only add, nothing that goes through `B` could have been
cheaper than 2. If you answered 1, you found the cheapest route yourself, which this program does not.
:::

So the rule is: **Dijkstra's algorithm is for costs that are never negative.** A cost of 0 is fine. Distances,
times and prices qualify, which covers most problems you will meet.

## What it costs

Count for a graph with V nodes and E edges.

- Every node is settled once, and at that moment each edge that leaves it is relaxed once. So there are at
  most E relaxations, each of them pushes at most one entry, and the heap never holds more than about E
  entries.
- Every entry is pushed once and popped once, at O(log E) each. The stale entries are among them.

Together that is O((V + E) log E) time. A graph has at most V² edges between different pairs of nodes, so
log E is at most 2 log V, and the usual way to say it is **O((V + E) log V)**. The space is O(V + E): the
costs and the heap.

Compare breadth-first search, at O(V + E). The heap costs a factor of log V, so when every edge costs the
same, the queue is the better tool.

::: quiz
Dijkstra's algorithm runs with a heap on a graph with V nodes and E edges. A cheaper route to a node pushes a
new entry, and a stale entry is skipped when it comes out. Which statement is right?

- [ ] The heap holds at most V entries, one per node, so the search costs O(V log V) :: A node gets a new entry every time a cheaper route to it is found, and the old entries stay in the heap until they come out. Count the pushes by edges, not by nodes.
- [x] The heap can hold up to about E entries, and the search costs O((V + E) log V) :: Right. Each edge is relaxed once, when the node it leaves is settled, and pushes at most one entry. Every entry costs one push and one pop of O(log E), and log E is at most 2 log V.
- [ ] Each edge may be relaxed once for every node, so the search costs O(V × E) :: An edge is relaxed only at the moment the node it leaves is settled, and a node is settled once: the test for stale entries sees to that.
- [ ] Stale entries make the answers wrong unless they are removed from the heap at once :: They cost a little time and nothing else. A stale entry comes out after its node has been settled with a better cost, and it is skipped.
:::

## The route, not only its cost

The lesson on breadth-first search recovered a route with a dict `came_from`, and the same works here. In
step 3, whenever a relaxation writes a better cost for `nb`, also note `came_from[nb] = node`. At the end,
begin at the target, follow the notes back to the start, and turn the list round. One thing is different. In
a breadth-first search the note of a node is written once. Here it is overwritten every time the cost of the
node is corrected, so it always goes with the best cost known.

::: note Coming from Java or C++
Java's `PriorityQueue` and C++'s `std::priority_queue` cannot lower the cost of an entry either, so the same
pattern is used there: push a second entry, and skip the stale one when it comes out. In C++ remember that
`std::priority_queue` puts the largest item on top unless you hand it `std::greater`. Textbooks often
describe the algorithm with an operation called decrease-key. With stale entries you reach the same cost
without it.
:::

## Your turn

::: arrange
Build the shortest form of the search. It keeps no table of known costs: every edge that leaves a settled
node puts an entry on the heap, and the first time a node comes off the heap, its cost is final. The program
prints the final cost of every node, in the order in which the nodes were settled.

```python
import heapq
roads = {"S": [("A", 5), ("B", 1)], "A": [("T", 1)], "B": [("A", 2)], "T": []}
heap, final = [(0, "S")], {}
while heap:
    cost, node = heapq.heappop(heap)
    if node not in final:
        final[node] = cost
        for nb, w in roads[node]:
            heapq.heappush(heap, (cost + w, nb))
print(final)
```
:::

::: exercise lgraph09 complete
The search with one change: no single target, but a budget. The loop is written for you. Fill in the test that
ends the search, and the relaxation.
:::

::: exercise lgraph10 write
Now the whole search on your own, on a graph that nobody hands you: a grid in which every cell has a price.
Decide first what a node is, what its neighbours are, and what it costs to move to one.
:::

::: explain
Dijkstra's algorithm declares the cost of a node final at the moment the node is taken from the heap, while
other nodes are still waiting. Why is that safe when no edge has a negative cost, and what goes wrong when
one has?
---
The node that is taken from the heap has the smallest known cost of all unsettled nodes. Any other route to
it would have to pass through another unsettled node, whose known cost is at least as large, and the edges
after that node can only add to the cost. So no route can be cheaper. With a negative edge the last step
fails: a route through a node that looks more expensive can become cheaper further on, after the first node
has been settled with a cost that is too high.
:::

## How to recognise it

Reach for Dijkstra's algorithm when the steps of a problem have **different costs** (minutes, distance,
money, effort) and the question asks for the **cheapest, fastest or shortest total** from one starting point.
The nodes may be towns, cells of a grid or states of a puzzle, as in the lesson on breadth-first search. What
changes is that a step carries a number, and the queue becomes a heap.

It does not apply in two cases. When every step costs the same, breadth-first search gives the same answer in
O(V + E), without a heap. And when a cost can be negative, a settled cost is not final any more and the
answers can be wrong. There are slower algorithms for that case; the name to know is Bellman-Ford.

Next, use it under the clock in the gym: alg59 (Network Delay Time) sends a signal from one node through a
network in which every link has a delay, and asks about all the nodes it reaches, not about one target.
