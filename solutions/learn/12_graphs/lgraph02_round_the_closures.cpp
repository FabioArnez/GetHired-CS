// lgraph02 · Round the Closed Junctions
//
// Every road is a vector<int> of two junctions.
#include "gym.hpp"

bool can_travel(int n, const vector<vector<int>>& roads, int start, int goal, const unordered_set<int>& closed) {
    // >>> SOLUTION
    if (closed.contains(start) || closed.contains(goal)) return false;
    vector<vector<int>> adj(n);
    for (const auto& road : roads) {
        adj[road[0]].push_back(road[1]);
        adj[road[1]].push_back(road[0]);  // a two-way road is entered in both directions
    }
    vector<bool> seen(n);
    seen[start] = true;
    vector<int> stack = {start};
    while (!stack.empty()) {
        int node = stack.back();
        stack.pop_back();
        if (node == goal) return true;  // no need to walk the rest
        for (int nb : adj[node]) {
            if (!seen[nb] && !closed.contains(nb)) {  // a closed junction never gets onto the stack
                seen[nb] = true;
                stack.push_back(nb);
            }
        }
    }
    return false;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + number of roads) time and space.
// * Another way: write seen[c] = true for every closed junction before the walk. The test in the loop is then one
//   test.
// * `for (auto road : roads)` would copy every small vector. `const auto&` only looks at it.
// * A recursive walk is not safe here: the stack of a program is about 8 MB, and a chain of 100,000 junctions can
//   need more. The program then stops without an exception that could be caught.
// <<< HIDE
