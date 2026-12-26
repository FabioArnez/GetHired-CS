// alg54 · Number of Islands
//
// The cells are `char`: compare with `'1'`. Rust has no recursion limit, but the stack has a fixed size (often 8 MB,
// 2 MB in a new thread), and exceeding it aborts the program. So the advice against deep recursion holds here too.

pub fn num_islands(grid: &[Vec<char>]) -> i32 {
    // >>> SOLUTION
    let rows = grid.len();
    let cols = grid.first().map_or(0, |row| row.len());
    let mut seen = vec![vec![false; cols]; rows];
    let mut islands = 0;
    for row in 0..rows {
        for col in 0..cols {
            if grid[row][col] != '1' || seen[row][col] {
                continue;
            }
            islands += 1; // unclaimed land: a new island. Now claim all of it.
            seen[row][col] = true;
            let mut todo = vec![(row, col)];
            while let Some((r, c)) = todo.pop() {
                // wrapping_sub turns 0 - 1 into a huge number, which the bounds check refuses.
                for (nr, nc) in [(r + 1, c), (r.wrapping_sub(1), c), (r, c + 1), (r, c.wrapping_sub(1))] {
                    if nr < rows && nc < cols && grid[nr][nc] == '1' && !seen[nr][nc] {
                        seen[nr][nc] = true; // mark on push: each cell enters the stack at most once
                        todo.push((nr, nc));
                    }
                }
            }
        }
    }
    islands
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time and extra space.
// * Indices are usize, which has no negative numbers: r - 1 panics for r = 0. Three ways out: wrapping_sub and one
//   bounds check, checked_sub (gives an Option), or i32 coordinates with casts.
// * An index outside a Vec panics; it never reads foreign memory. grid.get(nr) returns an Option instead.
// * grid.first().map_or(0, ...) covers the empty grid without a special case.
// * vec![vec![false; cols]; rows] clones the inner Vec, so the rows are independent.
// * A char is 4 bytes in Rust. For large ASCII grids, Vec<u8> with b'1' is the compact choice.
// <<< HIDE
