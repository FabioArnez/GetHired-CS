## In C++

The stack becomes a `queue`. It has `front()` and `pop()`: the first one reads, the second one removes and returns
nothing.

```cpp run like=trace1
map<char, int> distances(const map<char, vector<char>>& adj, char start) {
    map<char, int> dist = {{start, 0}};  // 1. the start has distance 0
    queue<char> waiting;                 //    and waits in the queue
    waiting.push(start);
    while (!waiting.empty()) {        // 4. repeat until the queue is empty
        char node = waiting.front();  // 2. take a node from the front
        waiting.pop();
        for (char nb : adj.at(node)) {
            if (!dist.contains(nb)) {  // 3. a neighbour without a distance
                dist[nb] = dist[node] + 1;
                waiting.push(nb);
            }
        }
    }
    return dist;
}

int main() {
    map<char, vector<char>> adj = {
        {'A', {'B', 'C'}},      {'B', {'A', 'D'}}, {'C', {'A', 'D', 'E'}},
        {'D', {'B', 'C', 'F'}}, {'E', {'C'}},      {'F', {'D'}},
    };
    cout << show(distances(adj, 'A')) << "\n";
}
```

With nodes 0 to n - 1, two vectors do the work of the dicts. This reads the path back from the goal:

```cpp part
vector<int> came_from(n, -1);  // -1: nobody led here (the start, and nodes that were never met)
...
vector<int> path;
for (int node = goal; node != -1; node = came_from[node]) path.push_back(node);
ranges::reverse(path);
```

Three things to know:

- `if (dist[nb] == 0)` is a trap on a map: the question itself inserts `nb` with the distance 0. Ask with `contains`. In
  a vector, start with -1 for "no distance yet".
- To go round by round, read the size once before the inner loop: `for (int k = waiting.size(); k > 0; --k)`. A loop
  that compares with `waiting.size()` every time also takes the nodes that it has just added.
- A `queue` has no `clear` and no loop over its elements. `deque` has both, with `push_back` and `pop_front`.
