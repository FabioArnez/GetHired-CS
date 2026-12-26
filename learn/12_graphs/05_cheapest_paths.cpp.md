## In C++

The heap is a `priority_queue` of pairs. The cost comes first in the pair, because pairs are compared from left to
right.

```cpp run like=run1
using Roads = unordered_map<char, vector<pair<char, int>>>;

optional<int> cheapest(const Roads& roads, char start, char target) {
    unordered_map<char, int> best;  // 1. the best cost known so far for every node
    for (const auto& [town, edges] : roads) best[town] = INT_MAX;
    best[start] = 0;
    priority_queue<pair<int, char>, vector<pair<int, char>>, greater<>> heap;  // smallest on top
    heap.push({0, start});
    while (!heap.empty()) {
        auto [cost, node] = heap.top();  // 2. the smallest known cost comes out first
        heap.pop();
        if (cost > best[node]) continue;  // a stale entry: skip it
        if (node == target) return cost;  // settled means final: stop here
        for (auto [nb, w] : roads.at(node)) {  // 3. relax the edges that leave it
            if (cost + w < best[nb]) {
                best[nb] = cost + w;
                heap.push({cost + w, nb});
            }
        }
    }
    return nullopt;  // the heap ran empty: no route to the target
}

int main() {
    Roads roads = {{'S', {{'A', 2}, {'T', 10}}},
                   {'A', {{'S', 2}, {'B', 3}}},
                   {'B', {{'A', 3}, {'T', 1}}},
                   {'T', {{'S', 10}, {'B', 1}}}};
    cout << show(cheapest(roads, 'S', 'T')) << "\n";
}
```

The test for stale entries needs no set here: an old entry holds a cost that is larger than the best one known now.

Three things to know:

- `INT_MAX` stands for infinity, but it is an ordinary number: `INT_MAX + 1` overflows. Only compare with it. Above,
  `cost` always belongs to a real route, so `cost + w` is safe. A route of many expensive roads needs `long long`.
- `auto [cost, node] = heap.top()` copies the entry. With `const auto&` the names would refer to an entry that `pop`
  removes in the next line.
- `greater<>` needs the type of the container in front of it, `vector<pair<int, char>>`. A line
  `using Entry = pair<int, char>;` makes the declaration shorter.
