// lgraph03 · Coins Within Reach
//
// A cell of the map is a byte here: b'#', b'.' or b'$'. The start (r, c) comes as i32, so a step can go below 0.

pub fn coins_in_reach(grid: &[String], r: i32, c: i32) -> i32 {
    let grid: Vec<&[u8]> = grid.iter().map(|row| row.as_bytes()).collect(); // grid[r][c] is a byte now
    let (rows, cols) = (grid.len() as i32, grid[0].len() as i32);
    let mut seen = vec![vec![false; cols as usize]; rows as usize]; // start: marked, and on the stack
    seen[r as usize][c as usize] = true;
    let mut stack: Vec<(i32, i32)> = vec![(r, c)];
    let mut coins = 0;
    while let Some((r, c)) = stack.pop() {
        // A cell was taken. Count the coin, if this cell has one.
        // >>> SOLUTION
        if grid[r as usize][c as usize] == b'$' {
            coins += 1;
        }
        // <<< SOLUTION
        // 1. step in each direction
        for (dr, dc) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let (nr, nc) = (r + dr, c + dc);
            // 2. inside the grid?  3. not rock?  4. new?  Then mark the cell and put it on the stack.
            // >>> SOLUTION
            if nr < 0 || nr >= rows || nc < 0 || nc >= cols {
                continue;
            }
            let (row, col) = (nr as usize, nc as usize);
            if grid[row][col] != b'#' && !seen[row][col] {
                seen[row][col] = true;
                stack.push((nr, nc));
            }
            // <<< SOLUTION
        }
    }
    coins
}

// >>> HIDE
// Notes
// -----
// Complexity: O(rows * cols) time and space.
// * A String cannot be indexed with grid[r][c], because a character may take several bytes. as_bytes gives a view of
//   the bytes that can be indexed, without a copy.
// * The cells are i32 while they may lie outside, and usize after the test of the bounds. With usize alone, 0 - 1
//   panics.
// * -1 as usize is a very large number, no error. So make the conversion after the test, never before it.
// * A HashSet<(i32, i32)> works too, because tuples have a hash. A table of marks is faster and as short.
// <<< HIDE
