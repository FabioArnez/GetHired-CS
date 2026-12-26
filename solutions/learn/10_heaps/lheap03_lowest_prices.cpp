// lheap03 · The k Lowest Prices, With Their Shops
//
// `heapq` puts the smallest tuple on top, but a `priority_queue` puts the **largest** one on top. So here the entry
// of part 1 must be a tuple that is largest for the worst quote. `heap.top()` reads the top, `heap.pop()` removes it
// and returns nothing.
#include "gym.hpp"

vector<pair<string, int>> lowest_prices(const vector<pair<string, int>>& quotes, int k) {
    using Entry = tuple<int, int, string>;
    priority_queue<Entry> heap;  // at most k entries; heap.top() is the WORST quote that is kept
    for (int arrival = 0; arrival < ssize(quotes); ++arrival) {
        const auto& [shop, price] = quotes[arrival];
        // 1. Build the heap entry for this quote: a tuple that is largest for the worst quote
        //    (the highest price and, among equal prices, the latest arrival). The shop goes last.
        // >>> SOLUTION
        Entry entry{price, arrival, shop};
        // === STUB
        // Entry entry;
        // // TODO: your code here
        // throw NotImplemented();
        // <<< SOLUTION
        if (ssize(heap) < k) {
            // 2. Fill: fewer than k quotes are kept, so this one gets in.
            // >>> SOLUTION
            heap.push(entry);
            // <<< SOLUTION
        } else {
            // 3. Challenge the top: if this quote is better than the worst kept quote, it takes its place.
            //    Otherwise it is forgotten.
            // >>> SOLUTION
            if (entry < heap.top()) {
                heap.pop();
                heap.push(entry);
            }
            // <<< SOLUTION
        }
    }
    vector<pair<string, int>> kept;
    for (; !heap.empty(); heap.pop()) {  // the worst comes out first ...
        const auto& [price, arrival, shop] = heap.top();
        kept.push_back({shop, price});
    }
    reverse(kept.begin(), kept.end());  // ... so turn the order round: best first
    return kept;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log k) time, O(k) extra space.
// * No negation is needed: the default priority_queue is a max-heap, and "the worst of the k cheapest" is a maximum.
//   For the k LARGEST you need a min-heap: priority_queue<T, vector<T>, greater<T>>.
// * The arrival number decides ties, so the shop names are never compared. Without it, equal prices would be ordered
//   by name.
// * Building the entry copies the shop name for every quote, also for those that lose. Comparing the price with
//   get<0>(heap.top()) first avoids nearly all of these copies.
// * priority_queue has no replace: pop and push walk the tree twice. With a plain vector, pop_heap and push_heap do
//   the same, and make_heap builds it in O(k).
// * partial_sort(v.begin(), v.begin() + k, v.end(), cmp) does the job in one call if all quotes are in memory, but it
//   is not stable: the comparison has to include the arrival.
// <<< HIDE
