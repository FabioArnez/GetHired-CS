// alg88 · Connected Components and Graph Valid Tree
#include "gym.hpp"

int count_components(int n, const vector<vector<int>>& edges) {
    // >>> SOLUTION
    // Union-find: start with n single nodes; each edge that joins two different sets removes one.
    vector<int> parent(n), size(n, 1);
    iota(parent.begin(), parent.end(), 0);
    auto find = [&](int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];  // path halving keeps the trees shallow
            x = parent[x];
        }
        return x;
    };
    int components = n;
    for (const auto& edge : edges) {
        int a = find(edge[0]), b = find(edge[1]);
        if (a == b) continue;  // connected already: the count does not change
        if (size[a] < size[b]) swap(a, b);
        parent[b] = a;  // hang the smaller tree under the larger one
        size[a] += size[b];
        --components;
    }
    return components;
    // <<< SOLUTION
}

bool valid_tree(int n, const vector<vector<int>>& edges) {
    // >>> SOLUTION
    // A tree on n nodes has exactly n - 1 edges. With that many, connected and acyclic are the same.
    if (ssize(edges) != n - 1) return false;
    vector<vector<int>> graph(n);
    for (const auto& edge : edges) {
        graph[edge[0]].push_back(edge[1]);
        graph[edge[1]].push_back(edge[0]);
    }
    vector<bool> seen(n);
    seen[0] = true;
    vector<int> todo{0};
    int reached = 0;
    while (!todo.empty()) {
        int u = todo.back();
        todo.pop_back();
        ++reached;
        for (int v : graph[u]) {
            if (seen[v]) continue;
            seen[v] = true;
            todo.push_back(v);
        }
    }
    return reached == n;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: count_components O((n + E) alpha(n)) time, O(n) space. valid_tree O(n + E) time and space, and O(1) when
//   the number of edges already decides.
// * valid_tree can be written as: n - 1 edges and count_components(n, edges) == 1. Say it: reuse is a good answer.
// * edges.size() is unsigned. n - 1 is computed in int first, so n = 0 would give -1 and compare as a huge number.
//   ssize (C++20) keeps both sides signed.
// * graph is a vector per node, with at least one allocation for each node that has edges. Union-find needs two flat
//   vectors, which is usually faster.
// * vector<int> todo{0} is a list with the element 0; vector<int> todo(0) would be empty. Braces and parentheses differ
//   for vector<int>.
// * A recursive DFS on a path of 10^5 nodes can overflow the stack (often 8 MB). That is a crash, not an exception.
// <<< HIDE
