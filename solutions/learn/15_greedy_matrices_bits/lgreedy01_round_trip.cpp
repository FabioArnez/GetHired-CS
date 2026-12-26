// lgreedy01 · Round Trip on a Ring Road
//
// `None` is `nullopt`. 10^5 amounts can add up to more than an `int` holds, so the sums are `long long`.
#include "gym.hpp"

optional<int> round_trip_start(const vector<int>& fuel, const vector<int>& cost) {
    int start = 0;        // the candidate: the station the drive would begin at
    long long tank = 0;   // what the candidate has left after the legs driven so far
    long long total = 0;  // fuel taken on minus fuel burned over all the legs, whatever the start
    for (int i = 0; i < ssize(fuel); ++i) {
        int gain = fuel[i] - cost[i];
        total += gain;
        // 1. extend: the candidate drives leg i
        tank += gain;
        // 2. test and restart: if the candidate ran dry on leg i, the next station becomes the candidate
        // >>> SOLUTION
        if (tank < 0) {
            start = i + 1;
            tank = 0;
        }
        // <<< SOLUTION
    }
    // 3. the ring: use `total` to decide whether any station works, and return the answer
    // >>> SOLUTION
    if (total < 0) return nullopt;
    return start;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * The amounts must be signed. With unsigned values, tank < 0 is never true, and the compiler says so only with
//   extra warnings switched on.
// * return total < 0 ? nullopt : start; does not compile, because the two sides have no common type. Two return
//   statements do, or optional<int>(start) on the right side.
// * LeetCode 134 returns -1 for "no station". An optional makes the caller look at that case.
// * total can also be computed by itself: accumulate(fuel.begin(), fuel.end(), 0LL) minus the same for cost. The 0LL
//   matters: with 0 the sum is an int.
// <<< HIDE
