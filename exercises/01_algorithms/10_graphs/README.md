# 10 · Graphs

A graph is nodes plus edges; trees, grids, word puzzles and dependency lists are all graphs in
disguise. Nearly every interview graph question is solved by one of five tools: **DFS/BFS
traversal** (connected components, flood fill), **BFS shortest path** (unweighted), **topological
sort** (dependencies), **Dijkstra** (non-negative weights) and **union-find** (connectivity while
edges arrive). The first step is always to say what the nodes and edges are.

## Recognise it

* An explicit graph: edge lists `[u, v]`, adjacency lists, `[u, v, w]` with weights.
* A **grid** where you move between neighbouring cells: islands, mazes, spreading processes.
* **Dependencies / prerequisites / "must come before"**: a directed graph; think topological sort.
* **"Minimum number of steps / moves / transformations"** with equal cost per step: BFS.
* **"Minimum total cost / time"** with different weights: Dijkstra.
* **"Are these connected?", "which edge creates a cycle?", merging groups**: union-find.
* An **implicit graph**: states and moves (words that differ by one letter, puzzle positions).

## Building the graph

```python
from collections import defaultdict, deque

graph = defaultdict(list)                # or [[] for _ in range(n)] when nodes are 0..n-1
for u, v in edges:
    graph[u].append(v)
    graph[v].append(u)                   # only for UNDIRECTED graphs

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
def neighbours(r, c, rows, cols):        # grid cells; check bounds BEFORE indexing:
    for dr, dc in DIRS4:                 # grid[-1] silently wraps around in Python
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield nr, nc
```

## Template 1: grid (or graph) traversal with a visited set

```python
def flood_fill(grid, r0, c0, seen):
    stack = [(r0, c0)]
    seen[r0][c0] = True                  # mark when PUSHING
    while stack:
        r, c = stack.pop()               # pop() = DFS; deque.popleft() = BFS; both visit the component
        for nr, nc in neighbours(r, c, len(grid), len(grid[0])):
            if grid[nr][nc] == "1" and not seen[nr][nc]:
                seen[nr][nc] = True
                stack.append((nr, nc))
```

Count how many times you start a fill from an unvisited land cell: that is the number of connected
components (Number of Islands, alg54). The explicit stack matters in Python: a recursive flood fill
on a 300 x 300 grid goes tens of thousands of calls deep and exceeds the recursion limit (~1000).

## Template 2: BFS shortest path (all steps cost the same)

```python
def bfs(start, target):
    dist = {start: 0}                    # doubles as the visited set
    queue = deque([start])
    while queue:
        u = queue.popleft()
        if u == target:
            return dist[u]               # first time popped = shortest
        for v in graph[u]:
            if v not in dist:            # mark on push, never twice in the queue
                dist[v] = dist[u] + 1
                queue.append(v)
    return -1
```

* **Multi-source BFS**: put all sources in the queue at distance 0 (Rotting Oranges, alg57).
* **By level**: `for _ in range(len(queue))` processes exactly one distance layer (one minute, one step).
* **8 directions**: loop `dr, dc` over `(-1, 0, 1)` (Shortest Path in a Binary Matrix, alg58).
* **Implicit neighbours**: generate them on the fly (Word Ladder, alg61, with wildcard buckets).
* **Bidirectional BFS**: expand the smaller of two frontiers, one from each end; stop when they meet.

## Template 3: topological sort

Kahn's algorithm (BFS on in-degrees), iterative and cycle-detecting:

```python
def topo_order(n, edges):                # edge (u, v): u must come before v
    graph = [[] for _ in range(n)]
    indegree = [0] * n
    for u, v in edges:
        graph[u].append(v)
        indegree[v] += 1
    queue = deque(x for x in range(n) if indegree[x] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    return order if len(order) == n else []    # leftover nodes lie on (or behind) a cycle
```

DFS three-colour version (cycle check; reverse post-order is a topological order):

```python
UNSEEN, ON_PATH, DONE = 0, 1, 2
state = [UNSEEN] * n
def has_cycle(u):
    state[u] = ON_PATH
    for v in graph[u]:
        if state[v] == ON_PATH or (state[v] == UNSEEN and has_cycle(v)):
            return True                  # an edge back into the current path
    state[u] = DONE
    return False
```

Two colours are not enough: a node reached twice through a diamond (0->1->3, 0->2->3) is not a
cycle. Only an edge into a node that is still ON_PATH is.

## Template 4: Dijkstra with heapq (non-negative weights)

```python
import heapq

def dijkstra(graph, src):                # graph[u] = [(v, w), ...], w >= 0
    dist = {}
    heap = [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if u in dist:
            continue                     # stale entry (heapq has no decrease-key)
        dist[u] = d                      # first pop is final
        for v, w in graph[u]:
            if v not in dist:
                heapq.heappush(heap, (d + w, v))
    return dist
```

O((V + E) log V). Negative weights break it: use Bellman-Ford (relax all edges V - 1 times, O(V E)).
Weights all equal: plain BFS. Weights 0 or 1: 0-1 BFS with a deque.

## Template 5: union-find (disjoint set union)

```python
parent = list(range(n))
rank = [0] * n

def find(x):
    root = x
    while parent[root] != root:
        root = parent[root]
    while x != root:                     # path compression: point the whole path at the root
        parent[x], x = root, parent[x]   # (right side evaluated first, so this is safe)
    return root

def union(a, b):                         # False if a and b were already connected
    ra, rb = find(a), find(b)
    if ra == rb:
        return False
    if rank[ra] < rank[rb]:              # union by rank: attach the shallower tree
        ra, rb = rb, ra
    parent[rb] = ra
    if rank[ra] == rank[rb]:
        rank[ra] += 1
    return True
```

Nearly O(1) per operation (inverse Ackermann). Use it for connectivity under edge insertions,
cycle detection in undirected graphs (Redundant Connection, alg60), Kruskal's MST, counting
components. It cannot delete edges.

## Which tool?

| The question | Tool | Cost |
|---|---|---|
| components, flood fill, reachability | DFS or BFS + visited | O(V + E) |
| fewest steps, all steps equal | BFS (multi-source if many starts) | O(V + E) |
| order with dependencies, detect a directed cycle | Kahn or DFS three-colour | O(V + E) |
| cheapest path, weights >= 0 | Dijkstra with heapq | O((V + E) log V) |
| connected yet? cycle in an undirected graph? | union-find | ~O(1) per edge |

## Common bugs

1. **Forgetting the visited set**: infinite loops on cycles, or exponential work on DAGs.
2. **Marking visited too late** (when popping instead of when pushing): the same node is queued once
   per incoming edge, which wastes time and memory on dense graphs and grids.
3. **Recursion depth**: recursive DFS on large grids or long chains raises `RecursionError` in Python.
   Use an explicit stack, or Kahn instead of recursive DFS.
4. **Bounds checks after indexing**: `grid[r - 1]` with `r = 0` wraps to the last row instead of failing.
5. **Edge direction**: "[a, b] means b before a" is an edge b -> a. Draw one example edge.
6. **Undirected edges added once**: add both `u -> v` and `v -> u`.
7. **Dijkstra without the stale-entry check**, or with negative weights.
8. **Recursive `find` without union by rank** on a long path: deep recursion.
9. **Mutating the input grid** (sinking islands) when the caller still needs it; say so or copy.
10. **1-indexed nodes**: allocate `n + 1` slots.

## How to talk it through in an interview

1. "The nodes are ..., the edges are ..., directed or not, weighted or not."
2. Name the tool from the table and its cost, in terms of V and E (or rows x cols).
3. Say what the visited structure is and when a node is marked.
4. Mention the Python specifics: `deque` for queues, `heapq` is a min-heap, recursion limit.
5. Test on a tiny example with a cycle or an unreachable node.

## Exercises, easiest first

| Id | Exercise | What it adds |
|---|---|---|
| alg54 | Number of Islands | grid flood fill; visited set; no recursion; leave the input alone |
| alg55 | Clone a Graph | traversal with an original -> copy map; cycles |
| alg57 | Rotting Oranges | multi-source BFS by level; counting minutes |
| alg87 | Pacific Atlantic Water Flow | reverse search from the borders, uphill; intersect two reachable sets |
| alg58 | Shortest Path in a Binary Matrix | BFS shortest path, 8 directions, blocked endpoints |
| alg60 | Redundant Connection | union-find with path compression and union by rank |
| alg88 | Connected Components and Graph Valid Tree | counting components; tree = connected + n - 1 edges |
| alg56 | Course Schedule: Cycles and Topological Order | Kahn's algorithm and DFS three-colour |
| alg89 | Alien Dictionary | building the graph from adjacent words; the prefix trap; topological sort |
| alg59 | Network Delay Time | Dijkstra with heapq and stale entries |
| alg61 | Word Ladder | BFS on an implicit graph; wildcard buckets; bidirectional BFS |
