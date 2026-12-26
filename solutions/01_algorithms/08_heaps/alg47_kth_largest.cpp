// alg47 · k-th Largest Element
//
// Values need 64 bits, so they are `long long`. Where the problem says `heapq`, use `priority_queue`.
// `nth_element` and `partial_sort` would do the whole exercise: write the selection yourself.
#include "gym.hpp"

long long find_kth_largest(const vector<long long>& nums, int k) {
    // >>> SOLUTION
    // greater<> makes it a min-heap: the smallest of the k largest values seen so far is on top.
    priority_queue<long long, vector<long long>, greater<long long>> heap;
    for (long long x : nums) {
        if (ssize(heap) < k) {
            heap.push(x);
        } else if (x > heap.top()) {  // x beats the weakest of the current top k
            heap.pop();
            heap.push(x);
        }
    }
    return heap.top();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log k) time, O(k) extra space.
// * The default priority_queue is a max-heap (it compares with less). greater turns it into a min-heap, and then the
//   container type has to be written out too, because it comes before the comparator.
// * There is no "replace the top" operation, so it is pop, then push. pop returns nothing: read top() first.
// * The library versions: nth_element(first, first + k - 1, last, greater<>()) is a quickselect, O(n) on average;
//   partial_sort is O(n log k). Both reorder the range, so with a const input they need a copy, O(n) memory.
// * top() on an empty queue is undefined behaviour. Here 1 <= k <= n, so the heap is never empty at the end.
// <<< HIDE
