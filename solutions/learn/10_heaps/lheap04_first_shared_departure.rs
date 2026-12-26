// lheap04 · The First Shared Departure
//
// There is no `range` object here: every timetable is a `Vec<i32>` of up to 10^6 minutes. Write the heap with a
// `BinaryHeap`.

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn first_shared_departure(timetables: &[Vec<i32>]) -> Option<i32> {
    // >>> SOLUTION
    let mut heap = BinaryHeap::new(); // one entry per line: (minute, line, position in that timetable)
    for (line, times) in timetables.iter().enumerate() {
        if let Some(&minute) = times.first() {
            heap.push(Reverse((minute, line, 0))); // 1. the front of every source
        }
    }
    let mut last = None; // the minute that was handed over last
    while let Some(Reverse((minute, line, position))) = heap.pop() {
        // 2. hand over the smallest front
        if last == Some(minute) {
            return last; // the same minute twice in a row: two different lines, because a line never repeats
        }
        last = Some(minute);
        if let Some(&next) = timetables[line].get(position + 1) {
            heap.push(Reverse((next, line, position + 1))); // 3. push the next item of the same source
        }
    }
    None
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O((k + m) log k) time if the answer is the m-th departure, O(k) space, however long the timetables are.
// * Reverse turns the order round, so the BinaryHeap hands out the smallest tuple. The pattern Reverse((a, b, c))
//   takes both wrappers off at once.
// * first() and get() return an Option, so an empty timetable and the end of a timetable need no test of an index.
// * The heap could hold iterators instead of positions, but the entries must be comparable, and iterators are not.
//   Put them in a Vec beside the heap and keep the line number in the entry.
// * `last` is an Option<i32>, so no real minute has to serve as "nothing yet".
// <<< HIDE
