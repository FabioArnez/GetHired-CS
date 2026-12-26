// lrust04 · Largest Step Between Neighbours
pub fn largest_step(nums: &[i32]) -> Option<i32> {
    // >>> SOLUTION
    nums.windows(2).map(|w| (w[0] - w[1]).abs()).max()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * windows(2) and max() both handle the short lists, so there is no special case and no len() - 1.
// * The difference of two values up to 10^9 is at most 2 * 10^9, which still fits in an i32 (2147483647).
//   abs_diff returns the distance as a u32 and never overflows.
// * With an index: for i in 1..nums.len() compares nums[i - 1] and nums[i], and is safe for an empty slice.
// <<< HIDE
