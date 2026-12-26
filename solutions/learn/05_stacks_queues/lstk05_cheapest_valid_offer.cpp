// lstk05 · The Cheapest Offer Still Valid
//
// The total can be larger than an `int` holds, so the function returns a `long long`.
#include "gym.hpp"

long long total_cost(const vector<int>& prices, int k) {
    deque<int> window;  // positions of the prices that can still be the lowest; prices rise front to back
    long long total = 0;
    for (int j = 0; j < ssize(prices); ++j) {
        int x = prices[j];
        // 1. Drop from the back what the new item beats: every position whose price is x or higher.
        // >>> SOLUTION
        while (!window.empty() && prices[window.back()] >= x) window.pop_back();
        // <<< SOLUTION
        window.push_back(j);  // 2. the new item joins at the back
        // 3. Drop from the front what has left the window: on day j only the days j - k + 1 to j are valid.
        // >>> SOLUTION
        if (window.front() <= j - k) window.pop_front();
        // <<< SOLUTION
        // 4. Read the front: it is the position of the lowest valid price. Add that price to `total`.
        // >>> SOLUTION
        total += prices[window.front()];
        // <<< SOLUTION
    }
    return total;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time. Each position enters the deque once and leaves it at most once. O(k) space.
// * j - k is negative on the first days. With int the test in step 3 is then simply false. With size_t it would wrap
//   around to a huge number, and valid prices would be thrown away.
// * pop_front and pop_back return nothing. Read front() or back() first if you need the value.
// * A multiset of the k valid prices gives the lowest in O(log k): *s.begin(). To remove an old price write
//   s.erase(s.find(old)), because s.erase(old) removes every copy.
// * A priority_queue cannot remove the price that expires. It can only throw away old entries when they reach the top.
// <<< HIDE
