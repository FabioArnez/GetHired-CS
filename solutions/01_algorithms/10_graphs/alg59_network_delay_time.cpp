// alg59 · Network Delay Time
//
// Where the problem says `heapq`, use `priority_queue`. It is a max-heap unless you give it another comparator.
#include "gym.hpp"

int network_delay_time(const vector<vector<int>>& times, int n, int k) {
    // >>> SOLUTION
    vector<vector<pair<int, int>>> graph(n + 1);  // node -> (neighbour, weight); nodes start at 1
    for (const auto& edge : times) graph[edge[0]].emplace_back(edge[1], edge[2]);

    vector<int> dist(n + 1, INT_MAX);  // the best time found so far
    dist[k] = 0;
    using Entry = pair<int, int>;  // (time, node): the time comes first, because the heap compares it first
    priority_queue<Entry, vector<Entry>, greater<Entry>> heap;
    heap.emplace(0, k);
    while (!heap.empty()) {
        auto [time, u] = heap.top();
        heap.pop();
        if (time > dist[u]) continue;  // stale entry: a faster way to u was found after it was pushed
        for (auto [v, w] : graph[u]) {
            if (time + w < dist[v]) {
                dist[v] = time + w;
                heap.emplace(dist[v], v);
            }
        }
    }
    int last = *max_element(dist.begin() + 1, dist.end());  // node 0 does not exist
    return last == INT_MAX ? -1 : last;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O((V + E) log V) time, O(V + E) space.
// * auto [time, u] = heap.top() has to copy: a reference would dangle after pop.
// * INT_MAX as "not reached" is safe only because nothing is added to it: time always comes from the heap. In a
//   Bellman-Ford loop, dist[u] + w would overflow; use long long or check first.
// * priority_queue cannot lower a key, so better entries are pushed and old ones skipped. The alternative is a
//   set<pair<int, int>> with erase and insert: no stale entries, but often slower in practice.
// * Weights up to 1000 on 5000 nodes fit in int. With weights up to 10^9 the sums need long long.
// * Edges as vector<int> cost one allocation each. In your own interface, use a struct Edge { int from, to, weight; }.
// <<< HIDE
