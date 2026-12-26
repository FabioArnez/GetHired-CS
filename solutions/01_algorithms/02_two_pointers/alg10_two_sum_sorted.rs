// alg10 · Two Sum on a Sorted Array
//
// Values and target need 64 bits, so they are `i64`; the sum of any two values fits as well. The answer is
// `vec![i, j]`, as indices (`usize`). O(1) extra space means: no `HashMap`, no `HashSet`, no copy of `nums`.

// >>> HIDE
use std::cmp::Ordering;

// <<< HIDE
pub fn two_sum_sorted(nums: &[i64], target: i64) -> Vec<usize> {
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, nums.len() - 1);
    while lo < hi {
        match (nums[lo] + nums[hi]).cmp(&target) {
            Ordering::Equal => return vec![lo, hi],
            Ordering::Less => lo += 1, // nums[lo] + (anything <= nums[hi]) is too small: nums[lo] is useless
            Ordering::Greater => hi -= 1, // nums[hi] + (anything >= nums[lo]) is too big: nums[hi] is useless
        }
    }
    panic!("no pair sums to target")
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * match on cmp: the compiler checks that all three cases are covered. A chain of if and else if can forget one.
// * nums.len() - 1 panics for an empty slice (or wraps around in a release build), because a usize cannot be
//   negative. The problem promises two elements or more.
// * hi -= 1 is safe, because lo < hi means that hi is at least 1.
// * If the sum itself might not fit, checked_add returns None, or compare as i128.
// * Real code would return Option<(usize, usize)>: no allocation, and "no pair" is part of the type.
// <<< HIDE
