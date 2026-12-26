// lintv02 · Free Times in a Working Day
//
// Each booking is a vector of two values, start and end, and so is each free time. Times go up to 10^12: use
// `long long`.
#include "gym.hpp"

vector<vector<long long>> free_times(const vector<vector<long long>>& bookings, long long opens, long long closes) {
    // >>> SOLUTION
    auto xs = bookings;  // a copy: the caller's list stays as it is
    sort(xs.begin(), xs.end());
    vector<vector<long long>> free;
    long long far = opens;  // the furthest end so far: the day is accounted for up to this moment
    for (const auto& booking : xs) {
        long long start = booking[0], end = booking[1];
        if (start > far) free.push_back({far, start});  // a gap between everything so far and this booking
        far = max(far, end);  // never far = end: this booking may lie inside an earlier, longer one
    }
    if (far < closes) free.push_back({far, closes});  // the time after the last booking has ended
    return free;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time for the sort, O(n) extra space for the sorted copy and the answer.
// * The local name free hides the C function free(void*). That is allowed. The names start and end are harmless too,
//   but a variable called max would hide the function that the loop needs.
// * free.push_back({far, start}) builds the inner vector from the two values. With round brackets, vector<long
//   long>(far, start) would mean far copies of start.
// * const auto& booking avoids a copy per round. auto booking would allocate memory for each one.
// * The answer is returned by value. The compiler builds it in place or moves it, so nothing is copied.
// <<< HIDE
