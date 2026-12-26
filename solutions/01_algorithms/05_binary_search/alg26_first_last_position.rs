// alg26 · First and Last Position of a Target
//
// Write the binary search yourself: partition_point and binary_search would do the whole exercise.

pub fn search_range(nums: &[i32], target: i32) -> Vec<i32> {
    // >>> SOLUTION
    // First index for which `before` is false (nums.len() if there is none).
    let first = |before: &dyn Fn(i32) -> bool| {
        let (mut lo, mut hi) = (0, nums.len());
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            if before(nums[mid]) {
                lo = mid + 1;
            } else {
                hi = mid;
            }
        }
        lo
    };
    let start = first(&|x| x < target);
    if nums.get(start) != Some(&target) {
        return vec![-1, -1];
    }
    let end = first(&|x| x <= target);
    vec![start as i32, end as i32 - 1]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * The library version: nums.partition_point(|&x| x < target) is the lower bound, with <= the upper bound.
//   binary_search finds some copy of the target, not the first one.
// * nums.get(start) returns None beyond the end, which saves a separate check.
// * hi = mid - 1 would be a trap here: with usize and mid = 0 it panics (or wraps in a release build). Half-open
//   ranges avoid the subtraction.
// <<< HIDE
