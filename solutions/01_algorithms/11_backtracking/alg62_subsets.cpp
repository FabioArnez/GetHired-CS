// alg62 · Subsets
#include "gym.hpp"

vector<vector<int>> subsets(const vector<int>& nums) {
    // >>> SOLUTION
    vector<vector<int>> out;
    vector<int> path;
    function<void(int)> backtrack = [&](int start) {
        out.push_back(path);  // every node of the recursion tree is a subset; push_back stores a copy
        for (int i = start; i < ssize(nums); ++i) {
            path.push_back(nums[i]);  // choose nums[i]
            backtrack(i + 1);         // explore: only later elements, so {1, 2} never comes back as {2, 1}
            path.pop_back();          // un-choose, so the next round starts from the same path
        }
    };
    backtrack(0);
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * 2^n) time, O(n) extra space besides the output.
// * push_back(path) copies the vector. push_back(std::move(path)) would be a bug: the recursion still needs path.
// * A lambda cannot call itself by name while `auto` is deducing its type. function<void(int)> solves that at the
//   price of an indirect call. A private member function, or a lambda that takes itself as `auto& self`, avoids it.
// * The size is known, so out.reserve(size_t(1) << n) saves the regrowing. Without it, growing moves the inner vectors
//   and does not copy them, because the move constructor of vector is noexcept.
// * In the bitmask version, 1 << n leaves the range of int at n = 31. Write 1ULL << n.
// <<< HIDE
