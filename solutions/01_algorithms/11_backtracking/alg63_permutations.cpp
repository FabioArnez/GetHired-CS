// alg63 · Permutations
//
// `next_permutation` would do the whole exercise: write the recursion yourself.
#include "gym.hpp"

vector<vector<int>> permutations(const vector<int>& nums) {
    // >>> SOLUTION
    vector<vector<int>> out;
    vector<int> path;
    vector<bool> used(nums.size());  // used[i]: nums[i] is already somewhere in path
    function<void()> backtrack = [&] {
        if (path.size() == nums.size()) {  // a leaf: every position is filled
            out.push_back(path);
            return;
        }
        for (size_t i = 0; i < nums.size(); ++i) {
            if (used[i]) continue;
            used[i] = true;  // choose
            path.push_back(nums[i]);
            backtrack();      // explore
            path.pop_back();  // un-choose: undo both pieces of state
            used[i] = false;
        }
    };
    backtrack();
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * n!) time, O(n) extra space besides the output.
// * The library way: sort a copy, then do { ... } while (next_permutation(a.begin(), a.end())). Without the sort it
//   starts in the middle and misses the smaller orders. It also handles repeated values correctly.
// * vector<bool> packs its values into bits, and used[i] returns a small proxy object, not a bool&. So
//   `auto& u = used[i]` does not compile. vector<char> behaves like any other vector.
// * Swapping inside one array needs neither used nor path: swap(a[k], a[i]), recurse, swap back.
// * 12! still fits in an int, 13! does not: compute a reserve() size in 64 bits.
// <<< HIDE
