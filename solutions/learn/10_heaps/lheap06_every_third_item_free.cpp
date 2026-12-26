// lheap06 · Every Third Item Is Free
//
// Each price fits in an `int`. The amount to pay is a sum of up to 10^5 prices, so it is a `long long`.
#include "gym.hpp"

vector<long long> amounts_to_pay(const vector<int>& prices) {
    // >>> SOLUTION
    priority_queue<int> free;  // the lower group: free.top() is the dearest free item
    priority_queue<int, vector<int>, greater<>> paid;  // the upper group: paid.top() is the cheapest paid item
    long long to_pay = 0;                              // always the sum of `paid`
    vector<long long> amounts;
    for (int n = 1; n <= ssize(prices); ++n) {
        int price = prices[n - 1];
        // 1. enter on the right side of the border
        if (!free.empty() && price < free.top()) {
            free.push(price);
        } else {
            paid.push(price);
            to_pay += price;
        }
        // 2. repair the sizes: at most one item is on the wrong side
        if (ssize(free) < n / 3) {
            to_pay -= paid.top();
            free.push(paid.top());
            paid.pop();
        } else if (ssize(free) > n / 3) {
            to_pay += free.top();
            paid.push(free.top());
            free.pop();
        }
        amounts.push_back(to_pay);  // 3. the sum is up to date
    }
    return amounts;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time per item, O(n log n) in total, O(n) memory.
// * The sum needs long long: 10^5 prices of 10^5 are 10^10. Every single price still fits in an int.
// * The default priority_queue is the max-heap and greater<> gives the min-heap: the opposite of heapq, and the
//   reverse of what the word "greater" suggests.
// * Read top() before pop(). pop() returns nothing, so that a copy that throws cannot lose the item.
// * A local variable named `free` hides the C function free. That is allowed, but some teams forbid it: free_items is
//   a safer name.
// <<< HIDE
