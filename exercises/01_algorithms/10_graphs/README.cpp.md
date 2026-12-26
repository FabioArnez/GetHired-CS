```cpp
vector<vector<int>> build_graph(int n, const vector<pair<int, int>>& edges) {  // nodes 0..n-1
    vector<vector<int>> graph(n);            // other names for nodes: unordered_map<string, vector<string>>
    for (auto [u, v] : edges) {
        graph[u].push_back(v);
        graph[v].push_back(u);               // only for UNDIRECTED graphs
    }
    return graph;
}


vector<pair<int, int>> neighbours(int r, int c, int rows, int cols) {  // grid cells; check bounds BEFORE indexing:
    vector<pair<int, int>> out;                                        // grid[-1] is undefined behaviour
    for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
        int nr = r + dr, nc = c + dc;
        if (0 <= nr && nr < rows && 0 <= nc && nc < cols) out.push_back({nr, nc});
    }
    return out;
}
```

```cpp
vector<vector<bool>> flood_fill(const vector<vector<char>>& grid, int r0, int c0) {
    int rows = grid.size(), cols = grid[0].size();
    vector<vector<bool>> seen(rows, vector<bool>(cols));
    vector<pair<int, int>> stack{{r0, c0}};
    seen[r0][c0] = true;                     // mark when PUSHING
    while (!stack.empty()) {
        auto [r, c] = stack.back();          // a vector gives DFS, a queue gives BFS; both visit the component
        stack.pop_back();
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            int nr = r + dr, nc = c + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            if (grid[nr][nc] == '1' && !seen[nr][nc]) {
                seen[nr][nc] = true;
                stack.push_back({nr, nc});
            }
        }
    }
    return seen;
}
```

```cpp
int bfs(const vector<vector<int>>& graph, int start, int target) {
    vector<int> dist(graph.size(), -1);      // -1: not reached; doubles as the visited set
    queue<int> todo;
    dist[start] = 0;
    todo.push(start);
    while (!todo.empty()) {
        int u = todo.front();
        todo.pop();
        if (u == target) return dist[u];     // first time popped = shortest
        for (int v : graph[u])
            if (dist[v] == -1) {             // mark on push, never twice in the queue
                dist[v] = dist[u] + 1;
                todo.push(v);
            }
    }
    return -1;
}
```

```cpp
vector<int> topo_order(int n, const vector<pair<int, int>>& edges) {  // edge (u, v): u must come before v
    vector<vector<int>> graph(n);
    vector<int> indegree(n), order;
    for (auto [u, v] : edges) {
        graph[u].push_back(v);
        ++indegree[v];
    }
    queue<int> todo;
    for (int x = 0; x < n; ++x)
        if (indegree[x] == 0) todo.push(x);
    while (!todo.empty()) {
        int u = todo.front();
        todo.pop();
        order.push_back(u);
        for (int v : graph[u])
            if (--indegree[v] == 0) todo.push(v);
    }
    if (ssize(order) < n) return {};         // leftover nodes lie on (or behind) a cycle
    return order;
}
```

```cpp
bool has_cycle(const vector<vector<int>>& graph) {  // a directed graph
    enum State { UNSEEN, ON_PATH, DONE };
    vector<State> state(graph.size(), UNSEEN);
    auto visit = [&](auto& self, int u) -> bool {
        state[u] = ON_PATH;
        for (int v : graph[u])
            if (state[v] == ON_PATH || (state[v] == UNSEEN && self(self, v)))
                return true;                 // an edge back into the current path
        state[u] = DONE;
        return false;
    };
    for (int u = 0; u < ssize(graph); ++u)
        if (state[u] == UNSEEN && visit(visit, u)) return true;
    return false;
}
```

```cpp
vector<long long> dijkstra(const vector<vector<pair<int, int>>>& graph, int src) {  // graph[u]: (v, w), w >= 0
    vector<long long> dist(graph.size(), -1);  // -1: not settled
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> heap;  // greater: smallest first
    heap.push({0, src});
    while (!heap.empty()) {
        auto [d, u] = heap.top();
        heap.pop();
        if (dist[u] != -1) continue;         // stale entry (priority_queue has no decrease-key)
        dist[u] = d;                         // first pop is final
        for (auto [v, w] : graph[u])
            if (dist[v] == -1) heap.push({d + w, v});
    }
    return dist;
}
```

```cpp
struct DSU {
    vector<int> parent, rank;
    DSU(int n) : parent(n), rank(n) { iota(parent.begin(), parent.end(), 0); }

    int find(int x) {
        int root = x;
        while (parent[root] != root) root = parent[root];
        while (x != root) x = exchange(parent[x], root);  // path compression: point the whole path at the root
        return root;
    }

    bool join(int a, int b) {                // union is a keyword; false if they were already connected
        int ra = find(a), rb = find(b);
        if (ra == rb) return false;
        if (rank[ra] < rank[rb]) swap(ra, rb);  // union by rank: attach the shallower tree
        parent[rb] = ra;
        if (rank[ra] == rank[rb]) ++rank[ra];
        return true;
    }
};
```
