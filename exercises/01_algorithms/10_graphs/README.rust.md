```rust
pub fn build_graph(n: usize, edges: &[(usize, usize)]) -> Vec<Vec<usize>> { // nodes 0..n
    let mut graph = vec![vec![]; n];     // other names for nodes: HashMap<String, Vec<String>>
    for &(u, v) in edges {
        graph[u].push(v);
        graph[v].push(u);                // only for UNDIRECTED graphs
    }
    graph
}


pub fn neighbours(r: usize, c: usize, rows: usize, cols: usize) -> Vec<(usize, usize)> { // grid cells
    [(1, 0), (-1, 0), (0, 1), (0, -1)]
        .into_iter()
        .filter_map(|(dr, dc)| Some((r.checked_add_signed(dr)?, c.checked_add_signed(dc)?)))  // None below 0
        .filter(|&(nr, nc)| nr < rows && nc < cols)
        .collect()
}
```

```rust
pub fn flood_fill(grid: &[Vec<char>], r0: usize, c0: usize) -> Vec<Vec<bool>> {
    let (rows, cols) = (grid.len(), grid[0].len());
    let mut seen = vec![vec![false; cols]; rows];
    let mut stack = vec![(r0, c0)];
    seen[r0][c0] = true;                 // mark when PUSHING
    while let Some((r, c)) = stack.pop() {  // a Vec gives DFS, VecDeque::pop_front BFS; both visit the component
        for (dr, dc) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let (Some(nr), Some(nc)) = (r.checked_add_signed(dr), c.checked_add_signed(dc)) else { continue };
            if nr < rows && nc < cols && grid[nr][nc] == '1' && !seen[nr][nc] {
                seen[nr][nc] = true;
                stack.push((nr, nc));
            }
        }
    }
    seen
}
```

```rust
use std::collections::VecDeque;

pub fn bfs(graph: &[Vec<usize>], start: usize, target: usize) -> Option<usize> {
    let mut seen = vec![false; graph.len()];
    let mut queue = VecDeque::from([(start, 0)]);  // (node, distance)
    seen[start] = true;
    while let Some((u, d)) = queue.pop_front() {
        if u == target {
            return Some(d);              // first time popped = shortest
        }
        for &v in &graph[u] {
            if !seen[v] {                // mark on push, never twice in the queue
                seen[v] = true;
                queue.push_back((v, d + 1));
            }
        }
    }
    None
}
```

```rust
use std::collections::VecDeque;

pub fn topo_order(n: usize, edges: &[(usize, usize)]) -> Option<Vec<usize>> { // edge (u, v): u must come before v
    let mut graph = vec![vec![]; n];
    let mut indegree = vec![0; n];
    for &(u, v) in edges {
        graph[u].push(v);
        indegree[v] += 1;
    }
    let mut queue: VecDeque<usize> = (0..n).filter(|&x| indegree[x] == 0).collect();
    let mut order = vec![];
    while let Some(u) = queue.pop_front() {
        order.push(u);
        for &v in &graph[u] {
            indegree[v] -= 1;
            if indegree[v] == 0 {
                queue.push_back(v);
            }
        }
    }
    (order.len() == n).then_some(order)  // leftover nodes lie on (or behind) a cycle
}
```

```rust
#[derive(Clone, Copy, PartialEq)]
enum State {
    Unseen,
    OnPath,
    Done,
}

pub fn has_cycle(graph: &[Vec<usize>]) -> bool { // a directed graph
    fn visit(u: usize, graph: &[Vec<usize>], state: &mut [State]) -> bool {
        state[u] = State::OnPath;
        for &v in &graph[u] {
            if state[v] == State::OnPath || (state[v] == State::Unseen && visit(v, graph, state)) {
                return true;             // an edge back into the current path
            }
        }
        state[u] = State::Done;
        false
    }
    let mut state = vec![State::Unseen; graph.len()];
    (0..graph.len()).any(|u| state[u] == State::Unseen && visit(u, graph, &mut state))
}
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

pub fn dijkstra(graph: &[Vec<(usize, i64)>], src: usize) -> Vec<Option<i64>> { // graph[u]: (v, w), w >= 0
    let mut dist = vec![None; graph.len()];
    let mut heap = BinaryHeap::from([(Reverse(0), src)]);  // Reverse: the smallest distance on top
    while let Some((Reverse(d), u)) = heap.pop() {
        if dist[u].is_some() {
            continue;                    // stale entry (BinaryHeap has no decrease-key)
        }
        dist[u] = Some(d);               // first pop is final
        for &(v, w) in &graph[u] {
            if dist[v].is_none() {
                heap.push((Reverse(d + w), v));
            }
        }
    }
    dist
}
```

```rust
pub struct DSU {
    parent: Vec<usize>,
    rank: Vec<u32>,
}

impl DSU {
    pub fn new(n: usize) -> Self {
        DSU { parent: (0..n).collect(), rank: vec![0; n] }
    }

    pub fn find(&mut self, mut x: usize) -> usize {
        let mut root = x;
        while self.parent[root] != root {
            root = self.parent[root];
        }
        while x != root {
            x = std::mem::replace(&mut self.parent[x], root);  // path compression: point the whole path at the root
        }
        root
    }

    pub fn join(&mut self, a: usize, b: usize) -> bool { // false if a and b were already connected
        let (mut ra, mut rb) = (self.find(a), self.find(b));
        if ra == rb {
            return false;
        }
        if self.rank[ra] < self.rank[rb] {
            (ra, rb) = (rb, ra);         // union by rank: attach the shallower tree
        }
        self.parent[rb] = ra;
        if self.rank[ra] == self.rank[rb] {
            self.rank[ra] += 1;
        }
        true
    }
}
```
