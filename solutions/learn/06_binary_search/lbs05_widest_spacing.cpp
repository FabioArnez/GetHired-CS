// lbs05 · Market Stalls Far Apart
//
// The positions and every distance between two of them fit in an `int`.
#include "gym.hpp"

int widest_spacing(const vector<int>& spots, int k) {
    auto can_place = [&](int gap) {
        // 2. feasible: can k stalls stand so that every two neighbours are at least `gap` apart?
        int placed = 1;         // the first stall goes on the first spot
        int last = spots[0];    // the position of the stall placed most recently
        for (int s : spots) {   // the first spot changes nothing: its distance to itself is 0, and gap >= 1
            // Put a stall on spot `s` if it is far enough from the last stall.
            // >>> SOLUTION
            if (s - last >= gap) {
                ++placed;
                last = s;
            }
            // <<< SOLUTION
        }
        return placed >= k;
    };

    // 1. The candidate is the gap. Gap 1 always works, because the spots are different integers. The gap
    //    `hi` below is longer than the whole street, so it surely fails.
    int lo = 1, hi = spots.back() - spots.front() + 1;
    // 3. A smaller gap is never harder to keep: can_place answers yes, ..., yes, no, ..., no.
    // 4. Search for the first gap that can NOT be kept, with the boundary loop.
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        // Throw away a half, using `can_place(mid)`.
        // >>> SOLUTION
        if (can_place(mid)) lo = mid + 1;  // so does every smaller gap: the first failure is to the right
        else hi = mid;                     // mid fails: it could be the first failure, so keep it
        // <<< SOLUTION
    }
    // 5. lo == hi is the first gap that fails. Return the largest gap that works.
    // >>> SOLUTION
    return lo - 1;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log R) time with R the length of the street, O(1) space.
// * The lambda captures spots by reference (`[&]`). With `[=]` it would hold its own copy of the vector.
// * To skip the first spot without a copy, loop over an index from 1, or write `for (int s : spots | views::drop(1))`
//   with the header <ranges>. vector<int>(spots.begin() + 1, spots.end()) inside the check would allocate memory in
//   every round.
// * If the spots came unsorted, sort them once before the search, not inside can_place.
// * With positions over the whole int range, spots.back() - spots.front() + 1 overflows. Then lo, hi and mid are long
//   long.
// <<< HIDE
