// alg13 · Trapping Rain Water
//
// The total can be larger than 32 bits, so the answer is an `i64`. A single height fits in an `i32`.

pub fn trap(heights: &[i32]) -> i64 {
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, heights.len()); // the bars lo..hi are not settled yet (hi is exclusive)
    let (mut left_max, mut right_max) = (0, 0); // highest bar seen in heights[..=lo] and heights[hi - 1..]
    let mut water = 0;
    while lo < hi {
        left_max = left_max.max(heights[lo]);
        right_max = right_max.max(heights[hi - 1]);
        if left_max <= right_max {
            // Some bar on the right is at least left_max tall, so the level at lo is exactly left_max.
            water += i64::from(left_max - heights[lo]);
            lo += 1;
        } else {
            water += i64::from(right_max - heights[hi - 1]); // the same from the other side
            hi -= 1;
        }
    }
    water
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * An exclusive hi avoids heights.len() - 1, which panics for an empty slice (or wraps around in a release
//   build).
// * Check the limits: 10^5 bars with up to 10^5 units each make 10^10, too much for an i32.
// * i64::from only compiles for conversions that cannot lose anything. `as` always compiles, so prefer from.
// * The version with two arrays uses scan: heights.iter().scan(0, |m, &h| { *m = h.max(*m); Some(*m) }) gives the
//   highest bar so far.
// <<< HIDE
