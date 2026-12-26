// lheap02 · Is This List a Heap?

pub fn is_min_heap(h: &[i32]) -> bool {
    // >>> SOLUTION
    // every item but the root has exactly one parent, and must not be smaller than it
    (1..h.len()).all(|i| h[i] >= h[(i - 1) / 2])
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * all() stops at the first item that breaks the rule, like the return inside a loop. On an empty range it is true,
//   which is right for a list of no or one item: 1..0 and 1..1 are empty ranges, not errors.
// * The range starts at 1. With 0 the formula (i - 1) / 2 would panic, because a usize cannot go below 0.
// * Looking down from the parents needs `h.get(2 * i + 1).is_none_or(|&child| child >= h[i])` for each child: get
//   returns None where a child does not exist.
// * There is no is_heap in the stable standard library. BinaryHeap keeps its items private, so only a heap that you
//   store in a Vec of your own needs this check.
// <<< HIDE
