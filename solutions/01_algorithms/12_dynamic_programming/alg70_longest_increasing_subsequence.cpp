// alg70 · Longest Increasing Subsequence
//
// Values need 64 bits, so they are `long long`. `lower_bound` and `upper_bound` are allowed: they are `bisect_left` and
// `bisect_right`, but they return iterators.
#include "gym.hpp"

int lis_length_dp(const vector<long long>& nums) {
    // >>> SOLUTION
    vector<int> length(nums.size(), 1);  // length[i]: the longest increasing subsequence that ends at index i
    int best = 0;
    for (size_t i = 0; i < nums.size(); ++i) {
        for (size_t j = 0; j < i; ++j)
            if (nums[j] < nums[i]) length[i] = max(length[i], length[j] + 1);  // nums[i] can follow nums[j]
        best = max(best, length[i]);  // the best one can end anywhere
    }
    return best;
    // <<< SOLUTION
}

int lis_length_fast(const vector<long long>& nums) {
    // >>> SOLUTION
    vector<long long> tails;  // tails[k]: smallest last value of an increasing subsequence of length k + 1; sorted
    for (long long x : nums) {
        auto it = lower_bound(tails.begin(), tails.end(), x);  // the first tail >= x
        if (it == tails.end()) tails.push_back(x);  // x extends the longest one so far
        else *it = x;                               // same length, but a smaller last value
    }
    return tails.size();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time for the table, O(n log n) for the fast version, O(n) space for both.
// * lower_bound keeps the order strict. upper_bound would let equal values follow each other: the longest
//   non-decreasing subsequence.
// * Compare the iterator with end() before you write through it: *tails.end() is undefined behaviour.
// * push_back may move the elements and so invalidates `it`. That is harmless here, because `it` is not used again.
// * Use the vector, not a set: std::lower_bound on the iterators of a set needs O(n) steps, only the member function
//   set::lower_bound is O(log n).
// * *max_element(v.begin(), v.end()) is undefined for an empty vector. Keeping `best` in the loop avoids that case.
// <<< HIDE
