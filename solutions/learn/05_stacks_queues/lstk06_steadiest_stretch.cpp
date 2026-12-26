// lstk06 · The Steadiest Stretch
#include "gym.hpp"

int smallest_spread(const vector<int>& readings, int k) {
    // >>> SOLUTION
    deque<int> low;   // positions; readings rise from front to back, the front is the window's lowest
    deque<int> high;  // positions; readings fall from front to back, the front is the window's highest
    int best = INT_MAX;
    for (int j = 0; j < ssize(readings); ++j) {
        int x = readings[j];
        while (!low.empty() && readings[low.back()] >= x) low.pop_back();  // 1. drop from the back what x beats
        low.push_back(j);                                                  // 2. the new item joins at the back
        while (!high.empty() && readings[high.back()] <= x) high.pop_back();  // the same with the test flipped
        high.push_back(j);
        if (low.front() <= j - k) low.pop_front();  // 3. drop from the front what has left the window
        if (high.front() <= j - k) high.pop_front();
        if (j >= k - 1) best = min(best, readings[high.front()] - readings[low.front()]);  // 4. read the fronts
    }
    return best;  // k <= n, so at least one window was full
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time. Each position enters each deque once and leaves it at most once. O(k) space.
// * front() of an empty deque is undefined behaviour. Neither deque is empty here: position j was just added.
// * j - k is negative at first, which is right with int. With size_t it wraps around and empties the deques.
// * With one multiset<int> the highest reading is *s.rbegin() and the lowest is *s.begin(). That is O(n log k), and a
//   shorter program. *s.end() is not the last element: it is one place behind it.
// * The spread of two readings can overflow if they use the whole range of int, for example 2 * 10^9 and -2 * 10^9.
// <<< HIDE
