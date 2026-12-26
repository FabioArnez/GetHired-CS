// lback04 · The Richest Walk
//
// `grid` is only lent for reading: you cannot change it, so there is nothing to put back at the end.

pub fn best_walk(grid: &[Vec<i32>]) -> i32 {
    // >>> SOLUTION
    let (rows, cols) = (grid.len(), grid[0].len());
    let mut on_path = vec![vec![false; cols]; rows]; // the cells of the walk so far
    let mut best = 0;
    for r in 0..rows {
        for c in 0..cols {
            if grid[r][c] != 0 {
                best = best.max(walk(grid, r, c, &mut on_path));
            }
        }
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
/// The most points of a walk that stands on (r, c) and goes on from there.
fn walk(grid: &[Vec<i32>], r: usize, c: usize, on_path: &mut Vec<Vec<bool>>) -> i32 {
    on_path[r][c] = true; // mark
    let mut best_after = 0; // stopping here is always allowed
    for (dr, dc) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
        let nr = r.wrapping_add_signed(dr); // below 0 this gives a very large number, which is outside
        let nc = c.wrapping_add_signed(dc);
        if nr < grid.len() && nc < grid[0].len() && grid[nr][nc] != 0 && !on_path[nr][nc] {
            best_after = best_after.max(walk(grid, nr, nc, on_path)); // explore
        }
    }
    on_path[r][c] = false; // unmark: another walk may come through this cell
    grid[r][c] + best_after
}

// Notes
// -----
// Complexity: exponential in the number of cells, about 3^(cells) at worst. O(rows * cols) space.
// * The recursion is a function of its own, because a closure cannot call itself. The grid is lent for reading, the
//   marks are lent for changing, and both are handed on at every call.
// * Without a table of marks: make a copy with grid.to_vec(), write 0 into a cell while it is on the path, and write
//   its number back afterwards. A 0 already means "do not enter".
// * With 16 cells, the marks also fit into the bits of one u16. Passed by value, such a mask needs no unmarking.
// <<< HIDE
