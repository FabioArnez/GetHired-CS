// lpy09 · The Last Rock
//
// `BinaryHeap` has the largest item on top, so nothing is negated here: every weight goes in as it is.
use std::collections::BinaryHeap;

pub fn last_rock(weights: &[i32]) -> i32 {
    let mut heap = BinaryHeap::from(weights.to_vec()); // 1. build the heap: O(n)
    while heap.len() > 1 {
        let first: i32;
        let second: i32;
        // 2. Take the largest, twice: the two heaviest rocks. Store their weights in `first` (the heavier one) and
        //    `second`.
        // >>> SOLUTION
        first = heap.pop().unwrap(); // there are at least two, so pop cannot return None
        second = heap.pop().unwrap();
        // <<< SOLUTION
        if first != second {
            // 3. Push what arrives: the rest of the heavier rock goes back into the heap.
            // >>> SOLUTION
            heap.push(first - second);
            // <<< SOLUTION
        }
    }
    heap.pop().unwrap_or(0)
}

// >>> HIDE
// Notes
// -----
// Complexity: at most n - 1 rounds of three O(log n) operations: O(n log n) time. The heap needs O(n) extra space.
// * pop returns an Option<i32>: None for an empty heap. unwrap says "I know that there is one", and unwrap_or(0) gives
//   the answer for the case that all rocks are gone.
// * BinaryHeap::from(vec) takes over the memory of the vector and builds the heap in O(n). to_vec makes the copy that
//   it needs, because the caller keeps the slice.
// * For the smallest on top, push std::cmp::Reverse(w) and take it apart with `let Reverse(w) = ...`.
// * iter() of a BinaryHeap visits the items in no useful order. into_sorted_vec() returns them in ascending order.
// <<< HIDE
