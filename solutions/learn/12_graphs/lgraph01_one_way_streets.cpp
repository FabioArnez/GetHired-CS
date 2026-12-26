// lgraph01 · Where One-Way Streets Lead
#include "gym.hpp"

vector<int> one_way_reach(int n, const vector<pair<int, int>>& streets, int start) {
    vector<vector<int>> adj(n);  // adj[u]: the junctions one street away from u
    for (const auto& [u, v] : streets) {
        // A street leads from u to v, and not back. Enter it in the adjacency list.
        // >>> SOLUTION
        adj[u].push_back(v);
        // <<< SOLUTION
    }
    vector<bool> seen(n);  // 1. start: marked, and on the stack
    seen[start] = true;
    vector<int> stack = {start};
    while (!stack.empty()) {  // 4. repeat until nothing waits
        int node = stack.back();  // 2. take a node
        stack.pop_back();
        for (int nb : adj[node]) {  // 3. look at each neighbour:
            // a neighbour that has not been seen is marked and put on the stack
            // >>> SOLUTION
            if (!seen[nb]) {
                seen[nb] = true;
                stack.push_back(nb);
            }
            // <<< SOLUTION
        }
    }
    vector<int> reached;  // in ascending order, because the junctions are visited in ascending order
    for (int v = 0; v < n; ++v)
        if (seen[v]) reached.push_back(v);
    return reached;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + number of streets) time and space.
// * The nodes are numbers from 0 to n - 1, so a vector<bool> does the work of the set in the lesson. It needs no
//   hashing, and reading it from 0 to n - 1 gives the answer in order without a sort.
// * vector<bool> stores one bit for each value. seen[nb] is fine to read and to write, but `auto& s = seen[nb]` does
//   not compile. A vector<char> has no such surprise.
// * back() reads the last element and pop_back() removes it. pop_back() returns nothing, so taking a node needs both.
// * push_back on `stack` inside the loop is safe, because the loop runs over adj[node], which does not change.
// <<< HIDE
