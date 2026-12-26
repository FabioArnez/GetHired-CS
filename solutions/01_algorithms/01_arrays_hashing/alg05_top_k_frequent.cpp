// alg05 · Top K Frequent Elements
#include "gym.hpp"

vector<int> top_k_frequent(const vector<int>& nums, int k) {
    // >>> SOLUTION
    unordered_map<int, int> counts;
    for (int x : nums) ++counts[x];  // a missing key starts at 0

    vector<vector<int>> buckets(nums.size() + 1);  // buckets[c]: the values that occur c times
    for (auto [value, c] : counts) buckets[c].push_back(value);

    vector<int> out;
    for (int c = nums.size(); c > 0; --c) {  // most frequent first
        for (int value : buckets[c]) {
            out.push_back(value);
            if (ssize(out) == k) return out;
        }
    }
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * Here the insertion by operator[] is welcome: ++counts[x] creates the counter with 0 and then adds one.
// * An empty vector allocates nothing, but each one still takes 24 bytes in `buckets`.
// * Heap alternative, O(m log k) for m distinct values: a priority_queue is a max-heap, so a heap that drops its
//   smallest count needs greater<> as the comparator, and pairs with the count in first place.
// * nth_element puts the k most frequent pairs in front in O(m) on average, without sorting them.
// * A comparator must be a strict order: `a.count >= b.count` is undefined behaviour, `>` is right.
// <<< HIDE
