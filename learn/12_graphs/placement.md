Questions for the placement check: can the learner already walk a graph with a `seen` set, and do they know
which walk gives the fewest steps?

::: predict
`adj` stores an undirected graph: for every node, the list of its neighbours. What does this program print?

```python
adj = {1: [2, 3], 2: [1, 3], 3: [1, 2, 4], 4: [3], 5: [6], 6: [5]}
seen = {1}
stack = [1]
while stack:
    node = stack.pop()
    for nb in adj[node]:
        if nb not in seen:
            seen.add(nb)
            stack.append(nb)
print(len(seen), 5 in seen)
```

The walk reaches everything that is connected to node 1: the nodes 1, 2, 3 and 4. The `seen` set keeps the
cycle 1, 2, 3 from sending the walk round for ever. Nodes 5 and 6 are joined only to each other, so the walk
never finds them.
:::

::: quiz
A maze is a grid of open cells and walls. One move goes from an open cell to an open cell next to it. A program
must report the smallest number of moves from the entrance to the exit. Which search is sure to give it?

- [ ] Depth first, with a stack: the first time the exit is reached, the route is the shortest :: A stack follows one corridor as far as it goes before it tries the next. It may reach the exit by a long detour while a short route was waiting on the stack.
- [x] Breadth first, with a queue: cells leave the queue in order of their distance from the entrance :: Right. All cells one move away are handled before any cell two moves away, and so on, so the first time the exit comes up, no shorter route can exist.
- [ ] Either one: both visit every cell once, so both find the same route :: Both visit every reachable cell once, but in different orders, and they reach the exit by different routes. Only one of the two orders goes by distance.
- [ ] Always step to the neighbour that lies closest to the exit in a straight line :: A wall can block that neighbour's way completely. The straight-line distance says nothing about the corridors, so this can walk into a dead end or take a detour.
:::
