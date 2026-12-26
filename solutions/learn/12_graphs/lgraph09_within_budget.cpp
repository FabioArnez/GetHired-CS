// lgraph09 · Within Budget
#include "gym.hpp"

vector<string> within_budget(const unordered_map<string, vector<pair<string, int>>>& roads, const string& start,
                             int budget) {
    unordered_map<string, int> best;  // 1. the best cost known so far for every node
    for (const auto& [node, edges] : roads) best[node] = INT_MAX;
    best[start] = 0;
    unordered_set<string> done;                            // the settled nodes
    using Entry = pair<int, string>;                       // (cost, node): the cost comes first and decides the order
    priority_queue<Entry, vector<Entry>, greater<>> heap;  // greater<> puts the smallest entry on top
    heap.push({0, start});
    while (!heap.empty()) {
        auto [cost, node] = heap.top();  // 2. the smallest known cost comes out first
        heap.pop();
        if (done.contains(node)) continue;  // a stale entry: skip it
        // The nodes come out in order of cost. If this one costs more than the budget, the search is over.
        // >>> SOLUTION
        if (cost > budget) break;
        // <<< SOLUTION
        done.insert(node);  // settled, and within the budget
        for (const auto& [nb, w] : roads.at(node)) {  // 3. relax the edges that leave it
            // Is the route to `nb` through `node` cheaper than the best one known so far?
            // Then write its cost down and put an entry for `nb` on the heap.
            // >>> SOLUTION
            if (cost + w < best[nb]) {
                best[nb] = cost + w;
                heap.push({cost + w, nb});
            }
            // <<< SOLUTION
        }
    }
    vector<string> answer(done.begin(), done.end());
    ranges::sort(answer);
    return answer;
}

// >>> HIDE
// Notes
// -----
// Complexity: O((V + E) log V) time in the worst case, far less when the budget is small.
// * INT_MAX stands for "no route known yet", and it is only compared: INT_MAX + w would overflow. cost + w is safe,
//   because cost comes from the heap and belongs to a real route.
// * The loop that writes INT_MAX is needed. For a node without an entry, best[nb] would insert 0, and no route is
//   cheaper than 0.
// * A priority_queue cannot lower the value of an entry. A second entry is pushed, and `done` skips the old one.
// * pair compares the cost first and the name second. A struct needs a comparison of its own.
// <<< HIDE
