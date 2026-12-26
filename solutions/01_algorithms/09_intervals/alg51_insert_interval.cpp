// alg51 · Insert an Interval
#include "gym.hpp"

vector<vector<int>> insert(const vector<vector<int>>& intervals, const vector<int>& new_interval) {
    // >>> SOLUTION
    int start = new_interval[0], end = new_interval[1];
    vector<vector<int>> out;
    auto it = intervals.begin();
    // 1) Entirely to the left: ends before the new interval starts (strict: touching merges).
    for (; it != intervals.end() && (*it)[1] < start; ++it) out.push_back(*it);
    // 2) Overlapping: starts no later than the new interval ends. Absorb it.
    for (; it != intervals.end() && (*it)[0] <= end; ++it) {
        start = min(start, (*it)[0]);
        end = max(end, (*it)[1]);
    }
    out.push_back({start, end});
    // 3) Entirely to the right.
    out.insert(out.end(), it, intervals.end());
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) for the output.
// * Test it != end() before you read *it: && stops at the first false, and *end() is undefined behaviour.
// * out.insert with a range appends the rest in one call and grows the vector at most once. push_back in the other
//   loops may grow it several times; out.reserve(intervals.size() + 1) avoids that.
// * partition_point finds both borders in O(log n), but copying the intervals stays O(n).
// * To insert into the caller's own vector, change the first overlapping interval and erase the others with one call
//   erase(first, last). Erasing them one by one moves the tail every time, O(n^2) in the worst case.
// <<< HIDE
