// alg18 · Sliding Window Maximum
//
// All values fit in an `int`. `nums[i : i + k]` in the statement means the `k` elements that start at index `i`.
#include "gym.hpp"

vector<int> max_sliding_window(const vector<int>& nums, int k) {
    // >>> SOLUTION
    deque<int> dq;  // indices; their values decrease from front to back
    vector<int> out;
    out.reserve(nums.size() - k + 1);
    for (int i = 0; i < ssize(nums); ++i) {
        // Anything at the back that is <= nums[i] can never be a window maximum again.
        while (!dq.empty() && nums[dq.back()] <= nums[i]) dq.pop_back();
        dq.push_back(i);
        if (dq.front() <= i - k) dq.pop_front();  // the largest value has left the window
        if (i >= k - 1) out.push_back(nums[dq.front()]);  // the first full window ends at index k - 1
    }
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (every index enters and leaves the deque at most once), O(k) space.
// * front() and back() of an empty deque are undefined behaviour. The test for empty() must come first; && does not
//   evaluate its right side when the left side is false.
// * i - k must be computed in int. With a size_t it wraps around for i < k, and every front would look expired.
// * A priority_queue of pairs (value, index) with late removal also works, in O(n log n). It cannot remove an element
//   from the middle, so old maxima stay inside until they reach the top.
// * multiset: O(n log k). erase(value) removes all equal elements; erase(find(value)) removes one.
// <<< HIDE
