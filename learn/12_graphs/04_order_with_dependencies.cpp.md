## In C++

The procedure is the same. The in-degrees are an `unordered_map<string, int>`, and the answer for a cycle is `nullopt`.

```cpp run like=trace1
optional<int> rounds(const unordered_map<string, vector<string>>& adj) {
    unordered_map<string, int> indeg;  // 1. count the in-degrees
    for (const auto& [node, later] : adj)
        for (const string& nxt : later) ++indeg[nxt];
    unordered_map<string, int> when;
    queue<string> free;
    for (const auto& [node, later] : adj) {  // 2. collect what waits for nothing
        if (indeg[node] == 0) {
            when[node] = 1;
            free.push(node);
        }
    }
    int last = 0;
    while (!free.empty()) {
        string node = free.front();  // 3. take one
        free.pop();
        last = when[node];
        for (const string& nxt : adj.at(node)) {
            if (--indeg[nxt] == 0) {  // 4. lower the count  5. collect what has become free
                when[nxt] = when[node] + 1;
                free.push(nxt);
            }
        }
    }
    if (when.size() < adj.size()) return nullopt;  // fewer taken than exist: a cycle
    return last;
}

int main() {
    unordered_map<string, vector<string>> adj = {
        {"boil", {"brew"}},   {"slice", {"toast"}}, {"brew", {"serve"}},
        {"toast", {"serve"}}, {"serve", {"eat"}},   {"eat", {}},
    };
    cout << show(rounds(adj)) << "\n";
}
```

Three things to know:

- `++indeg[nxt]` inserts a missing key with 0 and then adds 1. That is what counting needs. But a node that no arrow
  points to has no entry yet, so the loop in step 2 must go over `adj`, not over `indeg`.
- With tasks 0 to n - 1, `vector<vector<int>> adj(n)` and `vector<int> indeg(n)` replace both maps, and every node has
  its entry from the start.
- The order of an `unordered_map` differs from one compiler to another. When several orders are right, a test cannot
  compare yours with one fixed list. If the task asks for the smallest name first, use a `priority_queue` with
  `greater<>`.
