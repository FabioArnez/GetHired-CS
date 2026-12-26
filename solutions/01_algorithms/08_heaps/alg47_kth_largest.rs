// alg47 · k-th Largest Element
//
// Values need 64 bits, so they are `i64`. Where the problem says `heapq`, use `std::collections::BinaryHeap`.
// `select_nth_unstable` would do the whole exercise: write the selection yourself.

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn find_kth_largest(nums: &[i64], k: usize) -> i64 {
    // >>> SOLUTION
    // Reverse makes it a min-heap: the smallest of the k largest values seen so far is on top.
    let mut heap = BinaryHeap::with_capacity(k);
    for &x in nums {
        if heap.len() < k {
            heap.push(Reverse(x));
        } else if let Some(mut weakest) = heap.peek_mut() {
            if x > weakest.0 {
                *weakest = Reverse(x); // x takes its place; the heap restores its order when `weakest` is dropped
            }
        }
    }
    heap.peek().unwrap().0 // never empty, because k >= 1
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log k) time, O(k) extra space.
// * BinaryHeap is a max-heap. Reverse(x) compares the other way round, which turns it into a min-heap.
// * peek_mut replaces the top in one O(log k) step, where pop and push need two. If the value is not changed, it
//   costs nothing.
// * The library version: nums.to_vec().select_nth_unstable_by(k - 1, |a, b| b.cmp(a)) is a quickselect, O(n). It
//   reorders the slice, hence the copy.
// * BinaryHeap needs Ord. f64 is only PartialOrd (because of NaN), so scores need a wrapper that uses total_cmp.
// <<< HIDE
