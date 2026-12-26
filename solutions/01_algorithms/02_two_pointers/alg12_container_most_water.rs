// alg12 · Container With Most Water
//
// Every area fits in an `i32`.

pub fn max_area(heights: &[i32]) -> i32 {
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, heights.len() - 1);
    let mut best = 0;
    while lo < hi {
        let (left, right) = (heights[lo], heights[hi]);
        best = best.max((hi - lo) as i32 * left.min(right));
        // The shorter line limits the height. With any line in between it gets a narrower container that is at most as
        // tall, so it cannot beat the area just recorded.
        if left < right {
            lo += 1;
        } else {
            hi -= 1;
        }
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * hi - lo is a usize and a height is an i32: Rust never converts on its own. `as` cuts off silently what does not
//   fit; i32::try_from returns an error instead. The width is at most 10^5, so `as` is fine here.
// * Compute the largest product from the limits: 10^5 * 10^4 = 10^9 fits in an i32 (about 2.1 * 10^9).
// * heights.len() - 1 panics for an empty slice; the problem promises at least two lines.
// * Integers have max and min as methods. f64 has them too, but it is not Ord, so .iter().max() does not compile for
//   a list of f64.
// <<< HIDE
