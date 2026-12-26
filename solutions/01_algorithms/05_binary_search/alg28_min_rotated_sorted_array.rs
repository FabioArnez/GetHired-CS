// alg28 · Minimum of a Rotated Sorted Array

pub fn find_min(nums: &[i32]) -> i32 {
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, nums.len() - 1); // invariant: the index of the minimum is in lo..=hi
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if nums[mid] > nums[hi] {
            lo = mid + 1; // the drop is after mid, so the minimum is too
        } else {
            hi = mid; // nums[mid..=hi] is sorted: mid may be the minimum itself
        }
    }
    nums[lo]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * nums.len() - 1 is safe only because the list is never empty. With usize, 0 - 1 panics in a debug build and wraps in
//   a release build. A library function would return Option<i32>, as iter().min() does.
// * hi = mid never subtracts, so the closed range is safe with usize here (compare with alg25).
// * The library: let last = nums[nums.len() - 1]; nums.partition_point(|&x| x > last) is the index of the minimum.
// * nums.iter().min() is the O(n) baseline. For floats it does not compile, because f64 is not Ord (NaN): use
//   min_by(f64::total_cmp).
// <<< HIDE
