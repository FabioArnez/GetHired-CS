// alg48 · k Closest Points to the Origin
//
// A point is a `vector<int>` of two numbers. `heapq` is `priority_queue` here. It is a max-heap already, so there is
// nothing to simulate.
#include "gym.hpp"

vector<vector<int>> k_closest(const vector<vector<int>>& points, int k) {
    // >>> SOLUTION
    priority_queue<pair<int, int>> heap;  // (squared distance, index): the farthest of the k closest is on top
    for (int i = 0; i < ssize(points); ++i) {
        int x = points[i][0], y = points[i][1];
        int d = x * x + y * y;  // same order as the true distance, and exact
        if (ssize(heap) < k) {
            heap.emplace(d, i);
        } else if (d < heap.top().first) {  // closer than the farthest point we are keeping
            heap.pop();
            heap.emplace(d, i);
        }
    }
    vector<vector<int>> closest;
    for (; !heap.empty(); heap.pop()) closest.push_back(points[heap.top().second]);
    return closest;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log k) time, O(k) extra space.
// * x * x + y * y is at most 2 * 10^8 here and fits in an int. With coordinates up to 10^5 it would overflow: compute
//   it in long long then.
// * The heap holds indices, not points: a vector<int> per entry would be copied (an allocation) on every push.
// * pair compares first, then second, so no comparator is needed. For your own struct, pass one: a lambda works as
//   priority_queue<Item, vector<Item>, decltype(closer)>, and since C++20 it need not be given to the constructor.
// * priority_queue has no iterators: to read all its elements, pop them. When that is a problem, keep a plain vector
//   and call push_heap and pop_heap on it.
// * The library version: nth_element with a comparator on the distances, then resize(k). O(n) on average, on a copy.
// <<< HIDE
