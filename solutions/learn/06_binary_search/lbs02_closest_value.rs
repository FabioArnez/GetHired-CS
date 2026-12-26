// lbs02 · Closest Value in a Sorted List
//
// Every value and `x` fit in an `i32`. The distance between two of them may need more than 32 bits. Write the loop
// yourself: do not call `partition_point` or `binary_search`.

pub fn closest_value(nums: &[i32], x: i32) -> i32 {
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, nums.len()); // the first position whose value is at least x, or nums.len()
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if nums[mid] >= x {
            hi = mid; // mid passes: it could be the first such position
        } else {
            lo = mid + 1; // mid is smaller than x, and so is everything to its left
        }
    }
    // Everything to the left of lo is smaller than x, everything from lo on is at least x.
    // So the closest value is one of the two neighbours of the boundary.
    if lo == 0 {
        return nums[0]; // no value is smaller than x
    }
    if lo == nums.len() {
        return nums[lo - 1]; // no value is at least x
    }
    let (below, above) = (nums[lo - 1], nums[lo]);
    // `<=`: a tie goes to the smaller value
    if x.abs_diff(below) <= above.abs_diff(x) { below } else { above }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * abs_diff returns a u32, which holds every distance between two i32 values. (x - below).abs() can panic with an
//   overflow. The other way is to convert first: i64::from(x) - i64::from(below).
// * lo is a usize, so lo - 1 panics for lo == 0. The test for the left end must come before it.
// * The library version of the loop is nums.partition_point(|&v| v < x). Its closure says yes for the FIRST part, so
//   the test is turned round.
// * nums.binary_search(&x) returns Ok(position) or Err(position where x would go in). With repeated values, Ok may be
//   any of the equal positions, which does not matter here.
// <<< HIDE
