// alg83 · Buildings With an Ocean View

pub fn ocean_view(heights: &[i32]) -> Vec<usize> {
    // >>> SOLUTION
    let mut out = Vec::new();
    let mut tallest = 0; // the tallest building to the right of i; heights are >= 1, so 0 means "none yet"
    for (i, &h) in heights.iter().enumerate().rev() {
        if h > tallest {
            out.push(i); // strictly taller than everything to the right: an equal height blocks the view
            tallest = h;
        }
    }
    out.reverse(); // collected from right to left
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space besides the output.
// * The order of the adapters matters: enumerate().rev() keeps the true indices, rev().enumerate() counts from the
//   right end. enumerate can be reversed because a slice iterator knows its length.
// * (0..n).rev() is the way to count down with usize. A loop with i -= 1 panics below 0.
// * out.insert(0, i) moves every element each time: O(n^2) in total. push and one reverse is O(n).
// * If a height could be anything, start with None: tallest.is_none_or(|t| h > t).
// <<< HIDE
