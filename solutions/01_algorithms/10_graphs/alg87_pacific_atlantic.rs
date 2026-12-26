// alg87 · Pacific Atlantic Water Flow
//
// The answer is a list of `[r, c]`, as indices (`usize`).

pub fn pacific_atlantic(heights: &[Vec<i32>]) -> Vec<[usize; 2]> {
    // >>> SOLUTION
    let (rows, cols) = (heights.len(), heights[0].len());

    // All cells whose water can reach one of the given cells: a search UPHILL from all of them at once.
    let reachable = |sources: Vec<(usize, usize)>| {
        let mut seen = vec![vec![false; cols]; rows];
        for &(r, c) in &sources {
            seen[r][c] = true;
        }
        let mut stack = sources;
        while let Some((r, c)) = stack.pop() {
            // wrapping_sub turns 0 - 1 into a huge number, which the bounds check refuses.
            for (nr, nc) in [(r + 1, c), (r.wrapping_sub(1), c), (r, c + 1), (r, c.wrapping_sub(1))] {
                // Water flows from (nr, nc) to (r, c) if the neighbour is at least as high.
                if nr < rows && nc < cols && !seen[nr][nc] && heights[nr][nc] >= heights[r][c] {
                    seen[nr][nc] = true; // mark on push: each cell enters the stack at most once
                    stack.push((nr, nc));
                }
            }
        }
        seen
    };

    let border = |row: usize, col: usize| (0..rows).map(|r| (r, col)).chain((0..cols).map(|c| (row, c))).collect();
    let pacific = reachable(border(0, 0)); // the top row and the left column
    let atlantic = reachable(border(rows - 1, cols - 1)); // the bottom row and the right column

    let mut both = vec![];
    for r in 0..rows {
        for c in 0..cols {
            if pacific[r][c] && atlantic[r][c] {
                both.push([r, c]);
            }
        }
    }
    both
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time and space.
// * The closure takes the sources by value and goes on using that Vec as its stack: ownership moves in, nothing is
//   copied. It only reads heights, so it can be called twice.
// * collect in `border` needs no type: the compiler takes it from the parameter of `reachable`.
// * Indices are usize, so 0 - 1 has to be handled: wrapping_sub with one bounds check, or checked_sub.
// * Clippy prefers iterators to `for r in 0..rows` with indices. For grids where r and c are needed themselves,
//   indices are the clearer choice.
// <<< HIDE
