// alg29 · Koko Eating Bananas
//
// Piles, `h` and the answer fit in an `int`.
#include "gym.hpp"

int min_eating_speed(const vector<int>& piles, int h) {
    // >>> SOLUTION
    auto hours = [&](int k) {
        long long total = 0;  // up to 10^4 piles of 10^9 hours each: too much for an int
        for (int p : piles) total += (p + k - 1) / k;  // p / k rounded up, without floating point
        return total;
    };
    int lo = 1, hi = *max_element(piles.begin(), piles.end());  // at speed hi, every pile takes one hour
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (hours(mid) <= h) hi = mid;  // fast enough; maybe a slower speed is too
        else lo = mid + 1;              // too slow, and so is every speed below mid
    }
    return lo;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log M) time with M the largest pile, O(1) space.
// * The sum of the hours needs long long: at speed 1 it can reach 10^13. With accumulate, the type of the start value
//   decides: accumulate(..., 0) adds in int, 0LL adds in long long.
// * p + k - 1 stays below 2 * 10^9, which just fits in an int (2^31 - 1 is about 2.147 * 10^9). Say that you checked.
//   (p - 1) / k + 1 gives the same result for p >= 1 without the large sum.
// * ceil(p / k) is a classic mistake: p / k has already been rounded down as an integer division.
// * hours can stop as soon as total > h. The worst case stays the same.
// * max_element returns an iterator, and on an empty range it returns end(), which must not be dereferenced.
// <<< HIDE
