// ltwo02 · Count the Pairs Within a Limit
//
// The answer can be about 2 * 10^10, so the function returns an `i64`.

pub fn count_pairs_within(nums: &[i32], limit: i32) -> i64 {
    // >>> SOLUTION
    if nums.is_empty() {
        return 0;
    }
    let (mut lo, mut hi) = (0, nums.len() - 1);
    let mut count = 0;
    while lo < hi {
        if nums[lo] + nums[hi] <= limit {
            // nums[hi] is the largest partner of nums[lo]. If it fits, so does every position
            // from lo + 1 to hi: that is hi - lo pairs, counted without looking at them.
            count += (hi - lo) as i64;
            lo += 1;
        } else {
            hi -= 1; // too much even with the smallest partner: no pair with hi fits
        }
    }
    count
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (n - 1 rounds), O(1) extra space.
// * nums.len() - 1 on an empty slice panics in a debug build, so the empty list returns first. nums.len()
//   .saturating_sub(1) is another way: it stops at 0.
// * hi - lo is a usize. The cast to i64 is needed, because Rust never converts between number types by itself.
// * nums[lo] + nums[hi] is an i32. If the values may lie near 2^31, add them as i64::from(nums[lo]) + ...
// * The version with a binary search per value uses nums[i + 1..].partition_point(|&y| nums[i] + y <= limit).
// <<< HIDE
