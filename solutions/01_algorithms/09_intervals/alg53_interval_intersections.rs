// alg53 · Interval List Intersections

pub fn interval_intersection(first: &[[i32; 2]], second: &[[i32; 2]]) -> Vec<[i32; 2]> {
    // >>> SOLUTION
    let mut out = Vec::new();
    let (mut i, mut j) = (0, 0);
    while i < first.len() && j < second.len() {
        let ([a_start, a_end], [b_start, b_end]) = (first[i], second[j]);
        let (lo, hi) = (a_start.max(b_start), a_end.min(b_end));
        if lo <= hi {
            out.push([lo, hi]); // lo == hi: closed intervals that meet in one point
        }
        // Drop the interval that ends first: everything later in the other list starts after its end.
        if a_end < b_end {
            i += 1;
        } else {
            j += 1;
        }
    }
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(m + n) time, O(1) extra space besides the output.
// * The pattern [a_start, a_end] cannot fail for an array of length 2. With Vec<Vec<i32>> the length is unknown, and
//   the same pattern would need an else branch.
// * With iterators: keep two peekable() iterators, look at both with peek, and call next on the one that ends first.
//   That also works for streams, where there is nothing to index.
// * Only comparisons, no subtraction: endpoints at the limits of i32 cannot overflow.
// * The same function for other types: fn f<T: Ord + Copy>(first: &[[T; 2]], ...) works for times or dates too.
// <<< HIDE
