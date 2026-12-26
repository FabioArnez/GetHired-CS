// alg14 · Best Time to Buy and Sell Stock
#include "gym.hpp"

int max_profit(const vector<int>& prices) {
    // >>> SOLUTION
    int lowest = INT_MAX;  // cheapest price so far (the best day to have bought)
    int best = 0;          // not trading is always allowed
    for (int p : prices) {
        lowest = min(lowest, p);  // first, so that p - lowest is never negative (selling on the same day gives 0)
        best = max(best, p - lowest);
    }
    return best;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * Starting with INT_MAX covers the empty vector without a special case; prices[0] would be undefined behaviour
//   there.
// * The order of the two lines also prevents an overflow: with lowest still INT_MAX, p - lowest overflows as soon as
//   p is below -1. After the min it cannot.
// * std::max returns a reference to one of its arguments. `const int& m = max(best, p - lowest);` may refer to a
//   temporary that is gone at the end of the line. Store the result by value.
// * numeric_limits<int>::max() from <limits> is the C++ spelling of INT_MAX, and it works in templates.
// <<< HIDE
