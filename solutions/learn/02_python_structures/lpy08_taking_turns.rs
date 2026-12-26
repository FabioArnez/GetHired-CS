// lpy08 · Taking Turns Until Done

// >>> HIDE
use std::collections::VecDeque;

// <<< HIDE
pub fn finish_order(work: &[i32], turn: i32) -> Vec<usize> {
    // >>> SOLUTION
    // (job index, minutes left); the job that has waited longest is at the front
    let mut line: VecDeque<(usize, i32)> = work.iter().copied().enumerate().collect();
    let mut done = Vec::new();
    while let Some((job, left)) = line.pop_front() {
        // pop_front is O(1). Vec::remove(0) would shift the whole line
        if left <= turn {
            done.push(job);
        } else {
            line.push_back((job, left - turn)); // not finished: back of the line
        }
    }
    done
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per turn, so O(T) time for T turns in total, and O(n) space for the line.
// * while let Some(...) = line.pop_front() checks and takes in one step. When the queue is empty, pop_front returns
//   None and the loop ends.
// * pop_front moves the tuple out of the queue. So nothing is borrowed from it any more, and push_back is allowed.
// * copied() turns the &i32 of the iterator into i32. Without it the tuples would hold references.
// * VecDeque is a ring buffer: one block, whose first element may stand anywhere. An index still costs O(1), which a
//   LinkedList does not offer.
// <<< HIDE
