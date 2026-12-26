// lgraph10 · Cheapest Walk Across a Grid

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn cheapest_walk(grid: &[Vec<i32>]) -> i32 {
    // >>> SOLUTION
    let (rows, cols) = (grid.len(), grid[0].len());
    let mut best = vec![vec![i32::MAX; cols]; rows]; // the best cost known so far for every cell
    best[0][0] = grid[0][0]; // the walk stands on the first cell too
    let mut heap = BinaryHeap::from([Reverse((grid[0][0], 0, 0))]); // (known cost, row, column), smallest on top
    while let Some(Reverse((cost, r, c))) = heap.pop() {
        if cost > best[r][c] {
            continue; // a stale entry: a cheaper one for this cell came out earlier
        }
        if (r, c) == (rows - 1, cols - 1) {
            break; // the target is settled: its cost is final
        }
        // Below 0, wrapping_sub gives a very large number: the test against rows and cols refuses it.
        for (nr, nc) in [(r.wrapping_sub(1), c), (r + 1, c), (r, c.wrapping_sub(1)), (r, c + 1)] {
            if nr >= rows || nc >= cols {
                continue;
            }
            let next = cost + grid[nr][nc]; // stepping onto a cell costs that cell's number
            if next < best[nr][nc] {
                best[nr][nc] = next;
                heap.push(Reverse((next, nr, nc)));
            }
        }
    }
    best[rows - 1][cols - 1]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C * log(R * C)) time, O(R * C) space.
// * `cost > best[r][c]` finds stale entries without a set of settled cells: an old entry holds a cost that has been
//   improved since.
// * i32::MAX is only compared. The sum starts from a real cost, so it cannot overflow with these limits.
// * wrapping_sub keeps the four neighbours in one line with usize. A plain r - 1 panics for r = 0. Calculating in i32
//   and converting after the test is just as good.
// * Reverse is part of the entry: it is put around the tuple at push and taken off by the pattern at pop.
// <<< HIDE
