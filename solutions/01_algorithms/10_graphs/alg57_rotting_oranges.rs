// alg57 · Rotting Oranges
//
// The function owns `grid`: it is your own copy, and you may change it.

pub fn oranges_rotting(mut grid: Vec<Vec<i32>>) -> i32 {
    // >>> SOLUTION
    let (rows, cols) = (grid.len(), grid[0].len());
    let mut rotten = vec![]; // the oranges that rotted in the last minute; at the start all rotten ones
    let mut fresh = 0;
    for r in 0..rows {
        for c in 0..cols {
            match grid[r][c] {
                2 => rotten.push((r, c)),
                1 => fresh += 1,
                _ => {}
            }
        }
    }
    let mut minutes = 0;
    while fresh > 0 && !rotten.is_empty() {
        minutes += 1;
        let mut next = vec![];
        for (r, c) in rotten {
            // wrapping_sub turns 0 - 1 into a huge number, which the bounds check refuses.
            for (nr, nc) in [(r + 1, c), (r.wrapping_sub(1), c), (r, c + 1), (r, c.wrapping_sub(1))] {
                if nr < rows && nc < cols && grid[nr][nc] == 1 {
                    grid[nr][nc] = 2; // rot it now, so it is never added twice
                    fresh -= 1;
                    next.push((nr, nc));
                }
            }
        }
        rotten = next;
    }
    if fresh == 0 { minutes } else { -1 }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time and space.
// * Two Vecs, this minute and the next, replace the queue and make the levels explicit. `for (r, c) in rotten` consumes
//   the Vec, and `rotten = next` gives the name a new value: the compiler accepts it, because every path assigns it.
// * With one VecDeque: for _ in 0..queue.len() { ... }. The range is computed once, so pushes in the loop do not
//   change the number of rounds.
// * Taking Vec<Vec<i32>> by value says "I consume this". A caller that still needs the grid clones it, and the cost is
//   visible at the call. With &mut the caller would see the rotten grid.
// * An enum Cell { Empty, Fresh, Rotten } would make match complete without the _ arm.
// <<< HIDE
