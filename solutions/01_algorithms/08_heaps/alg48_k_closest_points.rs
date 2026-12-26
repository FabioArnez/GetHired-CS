// alg48 · k Closest Points to the Origin
//
// `heapq` is `std::collections::BinaryHeap` here. It is a max-heap already, so there is nothing to simulate.

// >>> HIDE
use std::collections::BinaryHeap;

// <<< HIDE
pub fn k_closest(points: &[[i32; 2]], k: usize) -> Vec<[i32; 2]> {
    // >>> SOLUTION
    let mut heap = BinaryHeap::with_capacity(k + 1); // (squared distance, point): the farthest is on top
    for &[x, y] in points {
        heap.push((x * x + y * y, [x, y])); // same order as the true distance, and exact
        if heap.len() > k {
            heap.pop(); // the farthest of k + 1 points cannot be among the k closest
        }
    }
    heap.into_iter().map(|(_, point)| point).collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log k) time, O(k) extra space.
// * "Push, then pop if there are too many" is shorter than comparing with the top first, and has the same bound. It
//   does more work when most points are far away.
// * A tuple is ordered if its parts are. [i32; 2] is Copy and Ord, so the point itself can sit in the heap. For a
//   payload without an order, store an index.
// * i32 is enough up to coordinates of about 32_000. Beyond that, x * x panics in a debug build and wraps in release:
//   convert with i64::from(x) first.
// * into_iter gives the elements in no particular order; into_sorted_vec would sort them, O(k log k).
// * The library version: select_nth_unstable_by_key(k - 1, |p| ...) on a copy, then truncate(k).
// <<< HIDE
