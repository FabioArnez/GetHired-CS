// lrec03 · Count the Runs, by Halves

pub fn count_runs(nums: &[i32], lo: usize, hi: usize) -> usize {
    if lo == hi {
        return 1; // 1. base case: one value is one run
    }
    let mid = lo + (hi - lo) / 2;
    // 2. smaller calls: the runs of the left half and the runs of the right half.
    // >>> SOLUTION
    let left = count_runs(nums, lo, mid);
    let right = count_runs(nums, mid + 1, hi);
    // <<< SOLUTION
    // 3. one step: join the two answers into the answer for lo to hi.
    // >>> SOLUTION
    if nums[mid] == nums[mid + 1] {
        left + right - 1 // one run crosses the cut: it was counted in both halves
    } else {
        left + right
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time for 2n - 1 calls, O(log n) stack: 100 000 values need 18 frames.
// * In Rust, slices cost nothing: &nums[..k] is a pointer and a length, not a copy as in Python. The idiomatic
//   version has one parameter: let (a, b) = nums.split_at(nums.len() / 2), then join by comparing a.last() with
//   b.first().
// * left + right - 1 cannot go below 0, because each half has at least one run. With usize that is worth a thought.
// * hi - lo panics if lo > hi (in a debug build), so an empty range is found at once and not by a full stack.
// * The library version: nums[lo..=hi].chunk_by(|a, b| a == b).count().
// <<< HIDE
