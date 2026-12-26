// alg25 · Binary Search
//
// Write the search yourself: do not use `binary_search`, `partition_point` or `position`.

pub fn search(nums: &[i32], target: i32) -> i32 {
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, nums.len()); // invariant: if target is present, its index is in lo..hi
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if nums[mid] == target {
            return mid as i32;
        }
        if nums[mid] < target {
            lo = mid + 1; // target is right of mid
        } else {
            hi = mid; // target is left of mid; hi itself is outside the range
        }
    }
    -1 // the range is empty: target is not there
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * Indices are usize. In the closed version, hi = mid - 1 panics in a debug build when mid is 0, and an empty slice
//   already fails at nums.len() - 1. The half-open range lo..hi never subtracts from an index.
// * The library: nums.binary_search(&target) returns Result<usize, usize>. Err(i) is the place where the target would
//   be inserted, so nothing is lost when it is absent.
// * An idiomatic signature returns Option<usize> instead of -1: the caller cannot use "not found" as an index.
// * match nums[mid].cmp(&target) with Less, Equal and Greater is an alternative to the two ifs, and the compiler checks
//   that no case is missing.
// * &[i32] accepts a Vec, an array or a part of one, and copies nothing.
// <<< HIDE
