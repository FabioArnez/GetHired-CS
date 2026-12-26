// lwin01 · Where the Coldest Stretch Starts
#include "gym.hpp"

int coldest_start(const vector<int>& temps, int k) {
    // 1. build the first window: days 0 to k - 1
    long long total = accumulate(temps.begin(), temps.begin() + k, 0LL);
    long long best_total = total;  // 3. record: the first window is the best so far, and it starts at day 0
    int best_start = 0;
    for (int i = k; i < ssize(temps); ++i) {  // 2. slide: day i enters
        // add the entering item and take off the leaving item
        // >>> SOLUTION
        total += temps[i] - temps[i - k];
        // <<< SOLUTION
        // 3. record: if this window is colder than the best so far, remember its total and where it starts
        // >>> SOLUTION
        if (total < best_total) {
            best_total = total;
            best_start = i - k + 1;
        }
        // <<< SOLUTION
    }
    return best_start;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space. Adding every stretch up again is O(n * k).
// * accumulate adds in the type of its last argument. With 0 instead of 0LL the sum is an int, whatever the type of
//   the variable that receives it.
// * temps.begin() + k must not go past end(). The problem promises k <= n, and without that promise it is undefined
//   behaviour, not a shorter window as with a Python slice.
// * min_element with a vector of all window sums also works, for O(n) extra memory.
// <<< HIDE
