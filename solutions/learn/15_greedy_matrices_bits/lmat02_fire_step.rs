// lmat02 · One Step of the Fire
//
// A cell is a `char`: 'T', 'F' or '.'.

pub fn fire_step(forest: &[Vec<char>]) -> Vec<Vec<char>> {
    // >>> SOLUTION
    let mut next = forest.to_vec(); // written to; `forest` is only read, so its values stay old
    for (r, row) in forest.iter().enumerate() {
        for (c, &cell) in row.iter().enumerate() {
            if cell != 'F' {
                continue;
            }
            for (dr, dc) in [(-1, 0), (1, 0), (0, -1), (0, 1)] {
                // One step to the left of column 0 becomes a huge number, and `get` answers None for it.
                let (nr, nc) = (r.wrapping_add_signed(dr), c.wrapping_add_signed(dc));
                if forest.get(nr).and_then(|row| row.get(nc)) == Some(&'T') {
                    next[nr][nc] = 'F';
                }
            }
        }
    }
    next
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time, and the same space for the new grid.
// * r - 1 on a usize 0 panics in a debug build. Three ways out: wrapping_add_signed with get as above,
//   checked_add_signed, which returns an Option, or i32 positions with a cast to usize after the test against the
//   edges.
// * to_vec clones every row, so the new grid shares nothing with the old one.
// * forest is a shared reference. Writing into it by mistake does not compile, and that is exactly the bug that this
//   exercise is about.
// * LeetCode often gives the grid as &mut Vec<Vec<char>>. Then the compiler no longer helps: keep the old grid with
//   clone.
// <<< HIDE
