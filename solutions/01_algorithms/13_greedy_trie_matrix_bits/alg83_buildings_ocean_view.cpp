// alg83 · Buildings With an Ocean View
#include "gym.hpp"

vector<int> ocean_view(const vector<int>& heights) {
    // >>> SOLUTION
    vector<int> out;
    int tallest = 0;  // the tallest building to the right of i; heights are >= 1, so 0 means "none yet"
    for (int i = ssize(heights) - 1; i >= 0; --i) {
        if (heights[i] > tallest) {  // strictly: an equal height blocks the view
            out.push_back(i);
            tallest = heights[i];
        }
    }
    reverse(out.begin(), out.end());  // collected from right to left
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space besides the output.
// * `for (size_t i = n - 1; i >= 0; --i)` never ends: an unsigned number is always >= 0. Use a signed index, or write
//   for (size_t i = n; i-- > 0;).
// * Inserting at the front of a vector (out.insert(out.begin(), i)) moves all elements each time: O(n^2) in total.
//   push_back and one reverse is O(n). A deque with push_front also works.
// * The heights go up to 10^9 and fit in an int. If they could be 0 or negative, tallest would start at INT_MIN, and a
//   building of exactly that height would be missed: optional<int> has no such gap.
// <<< HIDE
