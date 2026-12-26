// alg73 · Unique Paths with Obstacles
//
// The tests stay below 2^63, so `i64` is enough for the count.

pub fn unique_paths_with_obstacles(grid: &[Vec<i32>]) -> i64 {
    // >>> SOLUTION
    let cols = grid[0].len();
    let mut ways = vec![0i64; cols]; // ways[c]: paths to (current row, c); one row is enough
    ways[0] = 1; // as if we entered the first cell from above
    for row in grid {
        for c in 0..cols {
            if row[c] == 1 {
                ways[c] = 0; // no path goes through an obstacle
            } else if c > 0 {
                ways[c] += ways[c - 1]; // from above (the old value) + from the left
            }
        }
    }
    ways[cols - 1]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time, O(cols) space.
// * Overflow panics in a debug build and wraps silently in a release build. checked_add, wrapping_add and
//   saturating_add say which behaviour you want.
// * Indexing is the clear way here, because ways[c] and ways[c - 1] are both needed: iter_mut lends only one element
//   at a time.
// <<< HIDE
