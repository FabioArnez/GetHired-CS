// alg18 · Sliding Window Maximum
//
// All values fit in an `i32`. `nums[i : i + k]` in the statement is the slice `nums[i..i + k]`.

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn max_sliding_window(nums: &[i32], k: usize) -> Vec<i32> {
    // >>> SOLUTION
    let mut dq: VecDeque<usize> = VecDeque::new(); // indices; their values decrease from front to back
    let mut out = Vec::with_capacity(nums.len() + 1 - k);
    for (i, &x) in nums.iter().enumerate() {
        // Anything at the back that is <= x can never be a window maximum again.
        while dq.back().is_some_and(|&j| nums[j] <= x) {
            dq.pop_back();
        }
        dq.push_back(i);
        if dq[0] + k <= i {
            dq.pop_front(); // the largest value has left the window
        }
        if i + 1 >= k {
            out.push(nums[dq[0]]); // the first full window ends at index k - 1
        }
    }
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (every index enters and leaves the deque at most once), O(k) space.
// * is_some_and joins "not empty" and the comparison, so nothing has to be unwrapped.
// * dq[0] + k <= i and not dq[0] <= i - k: with usize the subtraction panics for i < k.
// * VecDeque is a ring buffer, O(1) at both ends. Vec::remove(0) moves all other elements.
// * The slow version is one line: nums.windows(k).map(|w| *w.iter().max().unwrap()).collect(). Good for testing the
//   fast one against it.
// <<< HIDE
