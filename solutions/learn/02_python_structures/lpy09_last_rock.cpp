// lpy09 · The Last Rock
//
// `priority_queue` has the largest item on top, so nothing is negated here: every weight goes in as it is.
#include "gym.hpp"

int last_rock(const vector<int>& weights) {
    priority_queue<int> heap(weights.begin(), weights.end());  // 1. build the heap: O(n)
    while (heap.size() > 1) {
        int first = 0, second = 0;
        // 2. Take the largest, twice: the two heaviest rocks. Store their weights in `first` (the heavier one) and
        //    `second`.
        // >>> SOLUTION
        first = heap.top();
        heap.pop();
        second = heap.top();
        heap.pop();
        // <<< SOLUTION
        if (first != second) {
            // 3. Push what arrives: the rest of the heavier rock goes back into the heap.
            // >>> SOLUTION
            heap.push(first - second);
            // <<< SOLUTION
        }
    }
    return heap.empty() ? 0 : heap.top();
}

// >>> HIDE
// Notes
// -----
// Complexity: at most n - 1 rounds of three O(log n) operations: O(n log n) time. The heap needs O(n) extra space.
// * top() only looks and pop() only removes, and pop returns nothing. So taking a value always needs both, in this
//   order.
// * The constructor with two iterators builds the heap in O(n). Pushing the values one by one costs up to O(n log n).
// * For the smallest on top write priority_queue<int, vector<int>, greater<int>>. Negated values work too, but -INT_MIN
//   overflows.
// * top() on an empty priority_queue is undefined behaviour, hence the check in the last line.
// <<< HIDE
