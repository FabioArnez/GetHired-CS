// lgraph02 · Round the Closed Junctions
#include "gym.hpp"

bool can_travel(int n, const vector<vector<int>>& roads, int start, int goal, const unordered_set<int>& closed) {
    if (closed.contains(start) || closed.contains(goal)) return false;
    vector<vector<int>> adj(n);
    for (const auto& road : roads) {
        adj[road[0]].push_back(road[1]);
        adj[road[1]].push_back(road[0]);
    }
    vector<int> seen = {start};  // a list, searched from the front for every road
    vector<int> stack = {start};
    while (!stack.empty()) {
        int node = stack.back();
        stack.pop_back();
        if (node == goal) return true;
        for (int nb : adj[node]) {
            if (ranges::find(seen, nb) == seen.end() && !closed.contains(nb)) {
                seen.push_back(nb);
                stack.push_back(nb);
            }
        }
    }
    return false;
}
