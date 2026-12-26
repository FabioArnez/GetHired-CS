// lgraph09 · Within Budget
#include "gym.hpp"

vector<string> within_budget(const unordered_map<string, vector<pair<string, int>>>& roads, const string& start,
                             int budget) {
    unordered_map<string, int> best;
    best[start] = 0;
    unordered_set<string> done;
    using Entry = pair<int, string>;
    priority_queue<Entry, vector<Entry>, greater<>> heap;
    heap.push({0, start});
    while (!heap.empty()) {  // the whole graph is searched, and the budget is looked at only at the end
        auto [cost, node] = heap.top();
        heap.pop();
        if (!done.insert(node).second) continue;
        for (const auto& [nb, w] : roads.at(node)) {
            if (!best.contains(nb) || cost + w < best[nb]) {
                best[nb] = cost + w;
                heap.push({cost + w, nb});
            }
        }
    }
    vector<string> answer;
    for (const auto& [node, cost] : best)
        if (cost <= budget) answer.push_back(node);
    ranges::sort(answer);
    return answer;
}
