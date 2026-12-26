// alg08 · Subarray Sum Equals K
//
// Within the constraints, every sum and the answer fit in an `i32`.

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn subarray_sum(nums: &[i32], k: i32) -> i32 {
    // >>> SOLUTION
    let mut seen = HashMap::from([(0, 1)]); // prefix sum -> how often; the empty prefix covers slices from index 0
    let (mut total, mut count) = (0, 0);
    for &x in nums {
        total += x;
        if let Some(&times) = seen.get(&(total - k)) {
            count += times; // earlier prefixes P with total - P == k
        }
        *seen.entry(total).or_insert(0) += 1; // after the lookup, so that we never count an empty slice
    }
    count
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * get never inserts, unlike the [] of a Python defaultdict or a C++ map. seen[&key] exists too, but it panics when
//   the key is missing.
// * `Some(&times)` copies the number out, so the borrow of the map ends before entry() needs it mutably.
// * Check the limits: 2 * 10^4 numbers give at most 2 * 10^8 slices, which fits. With 10^5 numbers it would be
//   5 * 10^9, and count would have to be an i64.
// * nums.iter().scan(..) can produce the prefix sums, but the plain loop is easier to follow.
// <<< HIDE
