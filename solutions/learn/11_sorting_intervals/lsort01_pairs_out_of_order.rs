// lsort01 · Pairs Out of Order
//
// 100,000 values in descending order have about 5 * 10^9 pairs out of order: the counts are `i64`.
// The tests run their own copy of the first two functions around your `merge_and_count`; they stand here to show
// where it is called.

/// The sorted values of `nums`, and its number of pairs that are out of order.
pub fn sort_and_count(nums: &[i32]) -> (Vec<i32>, i64) {
    if nums.len() <= 1 {
        return (nums.to_vec(), 0); // base case: nothing to sort, no pair
    }
    let (first, second) = nums.split_at(nums.len() / 2); // 1. split
    let (left, inside_left) = sort_and_count(first); // 2. sort the halves, and count the pairs inside each
    let (right, inside_right) = sort_and_count(second);
    let (merged, across) = merge_and_count(&left, &right); // 3. merge, and count the pairs across the cut
    (merged, inside_left + inside_right + across)
}

pub fn out_of_order(nums: &[i32]) -> i64 {
    sort_and_count(nums).1
}

pub fn merge_and_count(left: &[i32], right: &[i32]) -> (Vec<i32>, i64) {
    let mut out = vec![];
    let mut count: i64 = 0;
    let (mut i, mut j) = (0, 0);
    while i < left.len() && j < right.len() {
        let take_left: bool;
        // Compare the two fronts: `take_left` must be true when the front of `left` is the one to move.
        // Mind the tie.
        // >>> SOLUTION
        take_left = left[i] <= right[j];
        // <<< SOLUTION
        if take_left {
            out.push(left[i]);
            i += 1;
        } else {
            out.push(right[j]);
            j += 1;
            // The value that was moved stood behind all of `left` in the input. With how many values of
            // `left` did it form a pair that is out of order? Add that number to `count`.
            // >>> SOLUTION
            count += (left.len() - i) as i64;
            // <<< SOLUTION
        }
    }
    out.extend(&left[i..]); // one list has run out: copy the rest of the other
    out.extend(&right[j..]);
    (out, count)
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time and O(n) extra space, the cost of merge sort.
// * An i32 count is too small from about 65,536 values in descending order on: n * (n - 1) / 2 passes 2^31. A debug
//   build panics then, a release build gives a wrong number.
// * left.len() - i is a usize. Here it cannot go below 0, because the loop has just checked i < left.len(). `as i64`
//   is needed, since Rust never mixes integer types by itself.
// * split_at lends out both halves without a copy. Only the merge makes new vectors.
// * slice::sort is a stable merge sort too, with the same tie rule. It cannot count, so the merge is written by hand.
// <<< HIDE
