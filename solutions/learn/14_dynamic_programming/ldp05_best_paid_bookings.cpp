// ldp05 · The Best-Paid Bookings
//
// A booking is a tuple<int, int, int>. Take it apart as the loop does, or with get<0>(b), get<1>(b), get<2>(b).
#include "gym.hpp"

vector<int> best_bookings(const vector<tuple<int, int, int>>& bookings) {
    int n = ssize(bookings);
    if (n == 0) return {};
    vector<int> best(n);           // 1. the cell: best[i] is the largest total of a choice whose LAST booking is i
    vector<int> prev(n, -1);       // prev[i]: the booking chosen directly before i (-1: i is the first)
    for (int i = 0; i < n; ++i) {  // 4. the order: left to right
        auto [start, end, fee] = bookings[i];
        best[i] = fee;                 // 3. the base case: booking i on its own
        for (int j = 0; j < i; ++j) {  // 2. the recurrence: look back at every earlier booking j
            // May booking i follow booking j, and does that beat what best[i] holds so far?
            // If so, write the better total into best[i] and remember j in prev[i].
            // >>> SOLUTION
            if (get<1>(bookings[j]) <= start && best[j] + fee > best[i]) {
                best[i] = best[j] + fee;
                prev[i] = j;
            }
            // <<< SOLUTION
        }
    }
    int last = 0;
    // 5. the answer: the best choice may end with any booking. Set `last` to the position of the largest cell.
    // >>> SOLUTION
    last = ranges::max_element(best) - best.begin();
    // <<< SOLUTION
    vector<int> chosen;
    // Walk back from `last` along `prev` until it says -1, and append every position you pass to `chosen`.
    // >>> SOLUTION
    for (int at = last; at != -1; at = prev[at]) chosen.push_back(at);
    // <<< SOLUTION
    ranges::reverse(chosen);  // the walk met the bookings from the last one to the first one
    return chosen;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(n) space.
// * max_element returns an iterator, a place and not a value. The difference to begin() is the position. ranges::max
//   would give the largest total and lose the place.
// * -1 plays the part of None in prev. That works because no position is negative, and it makes the walk a plain for
//   loop.
// * A tuple has no names for its parts, so get<1>(b) says nothing to a reader. In your own code, write a struct
//   Booking { int start, end, fee; }.
// * Storing the chosen list in every cell needs no walk at the end, but it copies a list at every improvement: O(n^3)
//   in the worst case.
// <<< HIDE
