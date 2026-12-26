// alg58 · Shortest Path in a Binary Matrix
//
// The function owns `grid`: it is your own copy, and you may change it.

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn shortest_path_binary_matrix(mut grid: Vec<Vec<i32>>) -> i32 {
    // >>> SOLUTION
    let last = grid.len() - 1;
    if grid[0][0] != 0 || grid[last][last] != 0 {
        return -1;
    }
    grid[0][0] = 1; // a reached cell is marked as blocked, so it is never queued twice
    let mut queue = VecDeque::from([(0, 0, 1)]); // (row, column, cells on the path so far)
    while let Some((r, c, length)) = queue.pop_front() {
        if (r, c) == (last, last) {
            return length; // cells leave the queue in order of distance
        }
        // The 8 neighbours, cut off at the border. (r, c) itself is skipped, because it is marked.
        for nr in r.saturating_sub(1)..=(r + 1).min(last) {
            for nc in c.saturating_sub(1)..=(c + 1).min(last) {
                if grid[nr][nc] == 0 {
                    grid[nr][nc] = 1;
                    queue.push_back((nr, nc, length + 1));
                }
            }
        }
    }
    -1
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space.
// * saturating_sub stops at 0, so with usize the upper and left border need no special case.
// * grid.len() - 1 panics for an empty grid (usize has no -1). The problem promises n >= 1.
// * The compiler infers the types in the queue: r and c are usize because they index, length is i32 because it is
//   returned.
// * Option<i32> would say "no path" better than -1. In an interview, mention it and keep the asked signature.
// * If the moves had different costs: BinaryHeap with Reverse((cost, r, c)), which is Dijkstra.
// <<< HIDE
