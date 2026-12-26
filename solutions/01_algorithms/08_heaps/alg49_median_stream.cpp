// alg49 · Median of a Data Stream
#include "gym.hpp"

class MedianFinder {
public:
    void add_num(int x) {
        // >>> SOLUTION
        // Route x through `low`, so that every value in low stays <= every value in high.
        low.push(x);
        high.push(low.top());
        low.pop();
        if (high.size() > low.size()) {  // low has the same size as high, or one more
            low.push(high.top());
            high.pop();
        }
        // <<< SOLUTION
    }

    double find_median() const {
        // >>> SOLUTION
        if (low.size() > high.size()) return low.top();
        return (double(low.top()) + high.top()) / 2;
        // <<< SOLUTION
    }

private:
    // >>> SOLUTION
    priority_queue<int> low;                             // max-heap: the smaller half
    priority_queue<int, vector<int>, greater<int>> high;  // min-heap: the larger half
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
};

// >>> HIDE
// Notes
// -----
// Complexity: add_num O(log n), find_median O(1); O(n) space.
// * priority_queue is a max-heap. A min-heap needs all three type arguments, with greater<int> as the last.
// * pop returns nothing: read top() first.
// * (a + b) / 2 with two ints overflows for large values and drops the .5: convert to double before adding.
// <<< HIDE
