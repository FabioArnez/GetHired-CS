// lheap03 · The k Lowest Prices, With Their Shops
//
// `heapq` puts the smallest tuple on top, but a `BinaryHeap` puts the **largest** one on top. So here the entry of
// part 1 must be a tuple that is largest for the worst quote. `heap.peek()` returns an `Option` with a reference to
// the top, `heap.pop()` removes it.

use std::collections::BinaryHeap;

pub fn lowest_prices(quotes: &[(String, i32)], k: usize) -> Vec<(String, i32)> {
    // at most k entries; on top is the WORST quote that is kept
    let mut heap: BinaryHeap<(i32, usize, &str)> = BinaryHeap::new();
    for (arrival, (shop, price)) in quotes.iter().enumerate() {
        // 1. Build the heap entry for this quote: a tuple that is largest for the worst quote
        //    (the highest price and, among equal prices, the latest arrival). The shop goes last.
        // >>> SOLUTION
        let entry = (*price, arrival, shop.as_str());
        // === STUB
        // // TODO: your code here
        // let entry: (i32, usize, &str) = todo!();
        // <<< SOLUTION
        if heap.len() < k {
            // 2. Fill: fewer than k quotes are kept, so this one gets in.
            // >>> SOLUTION
            heap.push(entry);
            // <<< SOLUTION
        } else {
            // 3. Challenge the top: if this quote is better than the worst kept quote, it takes its place.
            //    Otherwise it is forgotten.
            // >>> SOLUTION
            if heap.peek().is_some_and(|worst| entry < *worst) {
                heap.pop();
                heap.push(entry);
            }
            // <<< SOLUTION
        }
    }
    let kept = heap.into_sorted_vec(); // best first: the smallest entry is the lowest price, earliest arrival
    kept.into_iter().map(|(price, _, shop)| (shop.to_string(), price)).collect()
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log k) time, O(k) extra space.
// * No negation is needed: BinaryHeap is a max-heap, and "the worst of the k cheapest" is a maximum. For the k
//   LARGEST you wrap the entries in std::cmp::Reverse.
// * The heap borrows the shop names as &str. Only the k winners are copied into new Strings at the end.
// * peek_mut replaces the top with one walk instead of two: `if let Some(mut worst) = heap.peek_mut() && entry <
//   *worst { *worst = entry; }`. The heap repairs itself when `worst` goes out of scope.
// * Entries must implement Ord. An f64 does not (NaN has no order), so a price as f64 needs total_cmp in a wrapper
//   type, or whole cents.
// * If all quotes are in memory and k is large, sort_by_key(|q| q.1) is simpler. It is stable, like sorted in Python.
// <<< HIDE
