// alg52 · Meeting Rooms II

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn min_meeting_rooms(intervals: &[[i32; 2]]) -> usize {
    // >>> SOLUTION
    let mut meetings = intervals.to_vec();
    meetings.sort_unstable(); // in order of start time
    let mut ends = BinaryHeap::new(); // min-heap (Reverse): when the rooms in use become free
    for [start, end] in meetings {
        // <=: a room freed at time t can host a meeting that starts at t.
        if ends.peek().is_some_and(|&Reverse(free_at)| free_at <= start) {
            ends.pop(); // reuse the room that is free first
        }
        ends.push(Reverse(end));
    }
    ends.len() // rooms are never closed, only reused: the number of rooms ever needed
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time (the sort and n heap operations), O(n) space.
// * is_some_and asks "is there a room, and is it free?" without an unwrap. The pattern &Reverse(free_at) takes the
//   number out of its wrapper.
// * Arrays compare element by element, so sort_unstable orders by start, then by end.
// * Without a heap: collect the starts and the ends into two Vec<i32>, sort both, and walk them with two indices.
// * With events (time, change), sort tuples (end, -1) and (start, 1): at equal times -1 comes first, which is right
//   for half-open meetings.
// <<< HIDE
