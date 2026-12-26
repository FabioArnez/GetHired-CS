// lgraph04 · Sealed Off From the Edge

pub fn sealed_cells(grid: &[String]) -> usize {
    // >>> SOLUTION
    // The plan as bytes, in lists of our own: a cell that has been reached is turned into wall.
    let mut plan: Vec<Vec<u8>> = grid.iter().map(|row| row.bytes().collect()).collect();
    let (rows, cols) = (plan.len(), plan[0].len());
    let mut stack = vec![];
    for r in 0..rows {
        for c in 0..cols {
            let on_edge = r == 0 || r == rows - 1 || c == 0 || c == cols - 1;
            if on_edge && plan[r][c] == b'.' {
                plan[r][c] = b'#'; // where the answer is known already: every open cell on the edge
                stack.push((r, c));
            }
        }
    }
    // One fill, with many start cells.
    while let Some((r, c)) = stack.pop() {
        for (dr, dc) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let (Some(nr), Some(nc)) = (r.checked_add_signed(dr), c.checked_add_signed(dc)) else {
                continue; // below 0
            };
            if nr < rows && nc < cols && plan[nr][nc] == b'.' {
                plan[nr][nc] = b'#';
                stack.push((nr, nc));
            }
        }
    }
    plan.iter().flatten().filter(|&&cell| cell == b'.').count() // what is still open was never reached
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time and space, for one fill.
// * The function has to make a list of bytes from the strings anyway. This copy belongs to it, so it can carry the
//   marks, and a second table is not needed.
// * checked_add_signed adds a step of 1 or -1 to a usize and gives None below 0. The other way is to calculate in i32
//   and to convert after the test of the bounds.
// * flatten walks over all cells of all rows. filter gets a reference to a reference there, therefore the `&&cell`.
// * A recursive fill is short, but one call for every cell of a large hall can overflow the stack.
// <<< HIDE
