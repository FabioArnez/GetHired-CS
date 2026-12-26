// alg76 · Maximum Subarray (Kadane)

pub fn max_subarray(nums: &[i32]) -> i32 {
    // >>> SOLUTION
    let mut best = nums[0]; // not 0: the subarray must not be empty, and all values may be negative
    let mut cur = 0; // the best sum of a subarray that ends just before x (0: start afresh)
    for &x in nums {
        cur = x.max(cur + x); // extend that subarray, or restart at x when it only drags the sum down
        best = best.max(cur);
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * i32::max(a, b) and a.max(b) are methods of every ordered type; there is no need to import std::cmp::max.
// * f64 has its own max, which ignores NaN, but the max of an iterator does not exist for f64: it is not Ord.
// * scan gives the running value as an iterator: nums.iter().scan(0, |cur, &x| { *cur = x.max(*cur + x); Some(*cur) })
//   followed by max(). It returns an Option, None for an empty list.
// * The largest sum here is 10^9, which fits in an i32. For larger values, add in i64.
// <<< HIDE
