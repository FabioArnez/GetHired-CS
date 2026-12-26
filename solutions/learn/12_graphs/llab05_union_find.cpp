// llab05 · Build Union-Find
//
// Three things differ from the text of the exercise:
// * `union` is a keyword in C++, so the method is called `unite`.
// * `parent()` is a method that returns your list of parents, because the tests look at the trees through it. They only
//   read it. In C++ a field cannot have the same name as a method, so the list itself needs another name.
// * An item that does not exist: throw out_of_range(...) where the text says IndexError.
// gym: union is unite
#include "gym.hpp"

class DisjointSets {
    // >>> SOLUTION
    vector<int> up;    // up[x] == x: x is a root
    vector<int> size;  // size[r] is the number of items under the root r; stale for every other item
    int groups_left;   // the number of roots, so that count() is O(1)
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION

public:
    // --- step 1 (and step 3: the sizes)
    explicit DisjointSets(int n) {
        // >>> SOLUTION
        up.resize(n);
        iota(up.begin(), up.end(), 0);  // every item is its own parent
        size.assign(n, 1);
        groups_left = n;
        // <<< SOLUTION
    }

    const vector<int>& parent() const {
        // >>> SOLUTION
        return up;
        // <<< SOLUTION
    }

    // --- step 1 (and step 4: path compression)
    int find(int x) {
        // >>> SOLUTION
        if (x < 0 || x >= ssize(up)) throw out_of_range("no item " + to_string(x));
        int root = x;
        while (up[root] != root) root = up[root];  // first walk: only look for the root
        while (up[x] != root) x = exchange(up[x], root);  // second walk: hang every item of the path under the root
        return root;
        // <<< SOLUTION
    }

    int count() const {
        // >>> SOLUTION
        return groups_left;
        // <<< SOLUTION
    }

    // --- step 2 (and step 3: by size)
    bool unite(int a, int b) {
        // >>> SOLUTION
        int ra = find(a), rb = find(b);
        if (ra == rb) return false;  // one group already: neither the count nor a size may change
        if (size[ra] < size[rb]) swap(ra, rb);  // ra is the root that stays; `<` keeps a's root on top in a tie
        up[rb] = ra;  // a root is re-hung, so its whole tree comes along
        size[ra] += size[rb];
        --groups_left;
        return true;
        // <<< SOLUTION
    }

    bool connected(int a, int b) {
        // >>> SOLUTION
        return find(a) == find(b);
        // <<< SOLUTION
    }

    // --- step 3
    int size_of(int x) {
        // >>> SOLUTION
        return size[find(x)];
        // <<< SOLUTION
    }

    // --- step 5
    vector<vector<int>> groups() {
        // >>> SOLUTION
        vector<vector<int>> result;
        vector<int> place(up.size(), -1);  // place[r]: where the group of the root r stands in result
        for (int x = 0; x < ssize(up); ++x) {  // ascending, so the lists and their order come out sorted
            int root = find(x);
            if (place[root] == -1) {
                place[root] = ssize(result);
                result.emplace_back();
            }
            result[place[root]].push_back(x);
        }
        return result;
        // <<< SOLUTION
    }
};

// >>> HIDE
// Notes
// -----
// Complexity: practically O(1) for each operation of a long series, O(n) for the constructor and for groups().
// * find changes the list (path compression), so it cannot be const, and neither can connected and size_of. Some
//   people declare the list `mutable` to keep them const. Then two threads that only ask questions still write to it.
// * exchange(up[x], root) writes root into the cell and returns the old value, so the way up is not lost.
// * up[-1] raises nothing here, and does not read the last cell either: it is undefined behaviour. The test at the
//   top of find protects all the other methods.
// * An unordered_map from root to list gives no order of the groups. The table `place` keeps them in the order in
//   which they were met.
// * Many short versions keep one list: a negative number at a root is minus the size of its group, any other number
//   is the parent.
// <<< HIDE
