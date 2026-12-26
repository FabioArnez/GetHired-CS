// lbs06 · The Smallest Truck
//
// Each weight fits in an `int`. The sum of all weights can reach 10^14, so the answer is a `long long`.
#include "gym.hpp"

long long smallest_truck(const vector<int>& weights, int days) {
    // >>> SOLUTION
    // One pass: fill each day as far as it goes. Needs capacity >= the heaviest parcel, which `lo` guarantees.
    auto feasible = [&](long long capacity) {
        int used = 1;
        long long load = 0;
        for (int w : weights) {
            if (load + w > capacity) {  // this parcel does not fit any more: it starts the next day
                ++used;
                load = 0;
            }
            load += w;
        }
        return used <= days;
    };

    // The candidates: the truck must carry the heaviest parcel, and carrying everything at once is enough.
    long long lo = *max_element(weights.begin(), weights.end());
    long long hi = accumulate(weights.begin(), weights.end(), 0LL);
    // A larger truck never needs more days, so feasible runs no, ..., no, yes, ..., yes: find the first yes.
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        if (feasible(mid)) hi = mid;  // enough: mid could be the smallest
        else lo = mid + 1;            // not enough, and no smaller truck is either
    }
    return lo;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log S) time with S the sum of the weights, O(1) space.
// * accumulate adds in the type of its start value. With 0 instead of 0LL the sum is an int and overflows, although
//   the result is stored in a long long.
// * load + w is computed in long long because load is one. Two int operands would be added in int first.
// * max_element returns an iterator, so it needs a `*`. On an empty vector it returns end(), which must not be read.
// * feasible can stop as soon as used > days. The worst case stays the same.
// <<< HIDE
