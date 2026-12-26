## In C++

The steps are the same. A `map` from a node to a `vector` of neighbours is the adjacency list, a `set` holds the marks,
and a `vector` is the stack.

```cpp run like=trace1
int main() {
    map<char, vector<char>> adj = {
        {'A', {'B', 'C'}}, {'B', {'A', 'C', 'D'}}, {'C', {'A', 'B', 'E'}}, {'D', {'B'}},
        {'E', {'C', 'F'}}, {'F', {'E'}},           {'G', {}},
    };
    set<char> seen = {'A'};      // 1. start: marked, and on the stack
    vector<char> stack = {'A'};
    while (!stack.empty()) {     // 4. repeat until nothing waits
        char node = stack.back();  // 2. take a node
        stack.pop_back();
        for (char nb : adj[node]) {  // 3. look at each neighbour
            if (!seen.contains(nb)) {
                seen.insert(nb);
                stack.push_back(nb);
            }
        }
    }
    cout << show(vector<char>(seen.begin(), seen.end())) << "\n";  // a set is sorted
}
```

In most interview problems the nodes are the numbers 0 to n - 1. Then no hashing is needed:

```cpp
int n = 5;
vector<vector<int>> adj(n);  // adj[u]: the neighbours of u
vector<bool> seen(n);        // seen[u]: has u been marked?
adj[3].push_back(4);
adj[4].push_back(3);
```

Three things to know:

- `adj[node]` on a map inserts an empty list for a name that is missing. The walk then goes on without a complaint. With
  `adj.at(node)` a wrong name raises an error, and `at` also works on a `const` map.
- A recursive walk needs a call for every node of the path. The stack of a program is usually about 8 MB, and when it is
  full the program stops without an exception. For a chain of 100 000 nodes, use a stack of your own.
- A recursive walk inside a function is written `function<void(int)> visit = [&](int node) { ... };`. With `auto` in
  place of the type, the lambda cannot use its own name.
