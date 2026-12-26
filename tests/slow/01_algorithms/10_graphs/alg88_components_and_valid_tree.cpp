// alg88 · Connected Components and Graph Valid Tree
#include "gym.hpp"

// Union-find that never shortens a path and does not look at the sizes: the trees become long chains.
int count_components(int n, const vector<vector<int>>& edges) {
    vector<int> parent(n);
    iota(parent.begin(), parent.end(), 0);
    auto find = [&](int x) {
        while (parent[x] != x) x = parent[x];
        return x;
    };
    int components = n;
    for (const auto& edge : edges) {
        int a = find(edge[0]), b = find(edge[1]);
        if (a == b) continue;
        parent[a] = b;
        --components;
    }
    return components;
}

bool valid_tree(int n, const vector<vector<int>>& edges) {
    return ssize(edges) == n - 1 && count_components(n, edges) == 1;
}
