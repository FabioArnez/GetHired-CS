// alg60 · Redundant Connection
//
// C++ has no recursion limit, but the stack has a fixed size (often 8 MB), and a program that uses more crashes. So
// the advice about deep recursion holds here too. `union` is a keyword: choose another name.
#include "gym.hpp"

// >>> HIDE
class DisjointSets {
public:
    explicit DisjointSets(int n) : parent(n), size(n, 1) { iota(parent.begin(), parent.end(), 0); }

    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];  // path halving: every other node skips one level
            x = parent[x];
        }
        return x;
    }

    // Joins the sets of a and b; false if they were one set already.
    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (size[a] < size[b]) swap(a, b);
        parent[b] = a;  // hang the smaller tree under the larger one
        size[a] += size[b];
        return true;
    }

private:
    vector<int> parent;  // parent[x] == x: x is the root of its set
    vector<int> size;    // number of nodes in the tree of a root
};

// <<< HIDE
vector<int> find_redundant_connection(const vector<vector<int>>& edges) {
    // >>> SOLUTION
    DisjointSets sets(edges.size() + 1);  // nodes start at 1
    for (const auto& edge : edges) {
        // The first edge that joins nothing closes the cycle, and so it is the last cycle edge in the input.
        if (!sets.unite(edge[0], edge[1])) return edge;
    }
    throw invalid_argument("no redundant edge");
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n alpha(n)) time, practically linear; O(n) space.
// * iota fills parent with 0, 1, 2, ... A constructor with one argument should be explicit: otherwise an int could be
//   converted to a DisjointSets without anybody noticing.
// * Members are initialised in the order of their declaration in the class, not in the order of the initialiser list.
// * find is not const, because it shortens the paths. That also means that two threads must not call it at once.
// * A recursive find with path compression is three lines, but without union by size a long path can make it 10^5
//   calls deep. A stack overflow is a crash, not an exception.
// * A function that must return a value has to end in return or throw: running off its end is undefined behaviour.
// <<< HIDE
