Questions for the placement check: can the learner already read a search that builds its results on one shared
path, and does the learner know when a mark must be taken back?

::: predict
`build` works on one list `path` and records a string when the path is complete. What does this program print?

```python
def build(n, path, out):
    if len(path) == n:
        out.append("".join(path))
        return
    for ch in "ab":
        if ch == "b" and path and path[-1] == "b":
            continue
        path.append(ch)
        build(n, path, out)
        path.pop()

out = []
build(3, [], out)
print(out)
```

The search fills three positions with `a` or `b` and leaves out a `b` that would follow a `b`. It goes depth
first and tries `a` before `b`, so the results come in this order: `aaa`, `aab`, `aba`, `baa`, `bab`. The
strings `abb`, `bba` and `bbb` are never built, because the check refuses the second `b` before the search
goes down.
:::

::: quiz
A program counts the routes through a grid from the top-left cell to the bottom-right cell that never use a
cell twice. It keeps a set of the cells on the route it is building, and adds a cell when it steps on it. When
must a cell be taken out of the set again?

- [ ] Never: a cell that has been visited stays visited, as in a flood fill :: A flood fill asks which cells can be reached, and for that one visit is enough. Here a later route may pass through the same cell, and it would find the cell blocked.
- [ ] Only when a route arrives at the goal: then the whole set is emptied for the next route :: The next route shares its first cells with this one, since the search steps back one cell and tries another direction. Those cells are still on the route. And a dead end never arrives at the goal, so its cells would stay in the set.
- [x] When the search steps back off the cell, once all that goes on from it is tried :: Right. The set then holds exactly the cells of the route that is being built, and a cell that one route gave up is free for the next.
- [ ] Before each of its four neighbours is tried, so that every direction starts fresh :: While a neighbour is being explored, the cell is part of the route that leads there. If it were taken out, the route could step back on to it and use it twice.
:::
