// llab05 · Build Union-Find
// gym: union is unite
#include "gym.hpp"

class DisjointSets {
    vector<int> up, size;

public:
    explicit DisjointSets(int n) : up(n), size(n, 1) { iota(up.begin(), up.end(), 0); }

    const vector<int>& parent() const { return up; }

    int find(int x) {
        if (x < 0 || x >= ssize(up)) throw out_of_range("no item");
        int root = x;
        while (up[root] != root) root = up[root];
        while (up[x] != root) x = exchange(up[x], root);
        return root;
    }

    int count() const {  // counts the roots again for every call
        int roots = 0;
        for (int x = 0; x < ssize(up); ++x)
            if (up[x] == x) ++roots;
        return roots;
    }

    bool unite(int a, int b) {
        int ra = find(a), rb = find(b);
        if (ra == rb) return false;
        if (size[ra] < size[rb]) swap(ra, rb);
        up[rb] = ra;
        size[ra] += size[rb];
        return true;
    }

    bool connected(int a, int b) { return find(a) == find(b); }

    int size_of(int x) { return size[find(x)]; }

    vector<vector<int>> groups() {
        vector<vector<int>> result;
        vector<bool> taken(up.size());
        for (int x = 0; x < ssize(up); ++x) {
            if (taken[x]) continue;
            vector<int> group;  // looks through all the items again for every group
            for (int y = 0; y < ssize(up); ++y)
                if (find(y) == find(x)) {
                    group.push_back(y);
                    taken[y] = true;
                }
            result.push_back(group);
        }
        return result;
    }
};
