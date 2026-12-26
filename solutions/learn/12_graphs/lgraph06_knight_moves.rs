// lgraph06 · Fewest Moves of a Knight
//
// The numbers are i32, so a step to a square outside the board can be written down before you test it.

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn knight_moves(n: i32, start: (i32, i32), goal: (i32, i32)) -> i32 {
    // >>> SOLUTION
    const JUMPS: [(i32, i32); 8] = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)];
    let cell = |(r, c): (i32, i32)| (r * n + c) as usize; // the place of a square in one long list
    let mut dist = vec![-1; (n * n) as usize]; // -1: not met yet
    dist[cell(start)] = 0;
    let mut queue = VecDeque::from([start]); // a state is a square (row, column)
    while let Some(square) = queue.pop_front() {
        if square == goal {
            break; // the first time the goal leaves the queue, its distance is final
        }
        // The rule that makes the neighbours.
        for (dr, dc) in JUMPS {
            let next = (square.0 + dr, square.1 + dc);
            let on_board = (0..n).contains(&next.0) && (0..n).contains(&next.1);
            if on_board && dist[cell(next)] == -1 {
                dist[cell(next)] = dist[cell(square)] + 1;
                queue.push_back(next);
            }
        }
    }
    dist[cell(goal)] // still -1 if the goal cannot be reached
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space.
// * A tuple has a hash, so HashMap<(i32, i32), i32> works as in Python. One list with the place r * n + c is faster.
// * (0..n).contains(&x) is the bounds test 0 <= x < n. It takes a reference.
// * The conversion to usize happens in one closure, and only for squares on the board.
// * -1 for "not met" keeps the list simple. Option<i32> says the same in the type, and the caller would get None.
// <<< HIDE
