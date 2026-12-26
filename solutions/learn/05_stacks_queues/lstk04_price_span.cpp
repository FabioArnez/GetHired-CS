// lstk04 · The Span of a Price
#include "gym.hpp"

vector<int> price_spans(const vector<int>& prices) {
    // >>> SOLUTION
    vector<int> spans;
    vector<int> stack;  // positions of the days that can still stop a later day; their prices fall
    for (int j = 0; j < ssize(prices); ++j) {
        // a day that is not higher cannot stop day j, or any later day
        while (!stack.empty() && prices[stack.back()] <= prices[j]) stack.pop_back();
        // The day now on top is the nearest earlier day with a higher price. The span starts on the day after it.
        spans.push_back(stack.empty() ? j + 1 : j - stack.back());
        stack.push_back(j);
    }
    return spans;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, because each day is pushed once and popped at most once. O(n) space.
// * Test empty() again after the loop: the loop may have removed everything, and back() would then be undefined
//   behaviour.
// * A guard saves that test: start with the position -1 on the stack and stop the loop there. Every span is then
//   j - stack.back(), without a special case. It needs a signed type.
// * spans.reserve(prices.size()) avoids the growing of the answer. It does not change the complexity.
// <<< HIDE
