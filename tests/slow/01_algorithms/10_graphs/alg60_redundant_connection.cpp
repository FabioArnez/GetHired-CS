// alg60 · Redundant Connection
#include "gym.hpp"

vector<int> find_redundant_connection(const vector<vector<int>>& edges) {
    int n = edges.size();
    vector<vector<int>> graph(n + 1);  // node -> the numbers of its edges
    for (int i = 0; i < n; ++i)
        for (int node : edges[i]) graph[node].push_back(i);
    for (int removed = n - 1; removed >= 0; --removed) {
        vector<char> seen(n + 1);
        seen[1] = true;
        vector<int> todo{1};
        int reached = 0;
        while (!todo.empty()) {
            int u = todo.back();
            todo.pop_back();
            ++reached;
            for (int i : graph[u]) {
                int v = edges[i][0] + edges[i][1] - u;
                if (i == removed || seen[v]) continue;
                seen[v] = true;
                todo.push_back(v);
            }
        }
        if (reached == n) return edges[removed];
    }
    return {};
}
