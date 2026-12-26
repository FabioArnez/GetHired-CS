// alg27 · Search in a Rotated Sorted Array

pub fn search_rotated(nums: &[i32], target: i32) -> i32 {
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, nums.len()); // invariant: if target is present, its index is in lo..hi
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if nums[mid] == target {
            return mid as i32;
        }
        let go_left = if nums[lo] <= nums[mid] {
            nums[lo] <= target && target < nums[mid] // nums[lo..=mid] is sorted: is target inside it?
        } else {
            target < nums[mid] || nums[hi - 1] < target // nums[mid..hi] is sorted: is target outside it?
        };
        if go_left {
            hi = mid;
        } else {
            lo = mid + 1;
        }
    }
    -1
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * The range is half-open, so its last element is nums[hi - 1]. The subtraction is safe: lo < hi means hi >= 1.
// * if is an expression: go_left gets its value from the two cases, and the bounds are changed in one place only.
// * (nums[lo]..nums[mid]).contains(&target) says the same as the first test. a <= b < c does not compile in Rust.
// * slice::rotate_left(k) builds the test data. For the version with two searches, split_at(k) gives both sorted parts,
//   and binary_search works on each; remember to add k to an index from the second part.
// * Every nums[i] is checked against the length. In a search with log n steps that cost does not matter.
// <<< HIDE
