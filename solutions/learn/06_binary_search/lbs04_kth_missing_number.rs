// lbs04 · The k-th Missing Number
//
// All values, `k` and the answer fit in an `i32`.

pub fn kth_missing(nums: &[i32], k: i32) -> i32 {
    // >>> SOLUTION
    // missing(i) = nums[i] - (i + 1): how many positive integers smaller than nums[i] are not in the list.
    // It never gets smaller as i grows, so "missing(i) >= k" runs no, ..., no, yes, ..., yes.
    let (mut lo, mut hi) = (0, nums.len()); // nums.len() means "no position passes": beyond the last value
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        let missing = nums[mid] - (mid as i32 + 1);
        if missing >= k {
            hi = mid; // at least k numbers are missing in front of nums[mid]: the answer is smaller than it
        } else {
            lo = mid + 1; // fewer than k are missing in front of nums[mid]: the answer is larger than it
        }
    }
    // Exactly lo values of the list are smaller than the answer. Counting from 1 up to the answer you pass
    // those lo values and k missing numbers, the answer being the k-th.
    k + lo as i32
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * Positions are usize and values are i32, so each formula that mixes them needs a conversion. `mid as i32` is safe
//   here because the list has at most 10^5 values. For an unknown length, i32::try_from(mid) checks it.
// * `as` binds more tightly than `+`: mid as i32 + 1 is (mid as i32) + 1, and k + lo as i32 is k + (lo as i32).
// * The closure of partition_point receives a value and not its position, so it does not fit here.
// * k + lo is at most 10^9 + 10^5 and fits in an i32. Without the limits, return an i64.
// <<< HIDE
