// lbs03 · The Deleted Song
#include "gym.hpp"

int deleted_position(const vector<int>& before, const vector<int>& after) {
    // 1. Name what you are looking for: the position in `before` of the deleted song. Give `lo` and `hi` their
    //    starting values, so that the answer is one of the positions from lo to hi, both included.
    // >>> SOLUTION
    int lo = 0, hi = after.size();
    // === STUB
    // int lo, hi;
    // // TODO: your code here
    // throw NotImplemented();
    // <<< SOLUTION
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        // 2. The question at mid: look at before[mid] and after[mid], and at nothing else.
        // 3. Keep the half that must contain the deletion. Whichever branch runs, the range must get smaller.
        // >>> SOLUTION
        if (before[mid] == after[mid]) lo = mid + 1;  // still in step: the deletion is to the right of mid
        else hi = mid;                                // out of step: the deletion is at mid or to its left
        // <<< SOLUTION
    }
    return lo;  // 4. lo == hi: the first position where the lists disagree, or the last position of `before`
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * hi = after.size() is also before.size() - 1. Because mid < hi, after[mid] is always a valid read. Reading one
//   past the end of a vector is not an exception in C++: it is undefined behaviour, and often returns some number.
// * The parameters are const references. With `vector<int> before` every call would copy the list, which is O(n) and
//   makes the binary search pointless.
// * The O(n) version is one library call: mismatch(after.begin(), after.end(), before.begin()) returns the first pair
//   of iterators at which the lists differ.
// <<< HIDE
