// lpy10 · Most Serious First, Then First Come
//
// An event is an `Option`: Some((severity, name)) when a patient arrives, and `None` when the doctor is free.

// >>> HIDE
use std::cmp::Reverse;
use std::collections::BinaryHeap;

// <<< HIDE
pub fn call_order(events: &[Option<(i32, String)>]) -> Vec<String> {
    // >>> SOLUTION
    // (severity, Reverse(arrival number), name): the largest tuple is on top and is called next.
    let mut waiting = BinaryHeap::new();
    let mut called = Vec::new();
    for (arrival, event) in events.iter().enumerate() {
        match event {
            // Among equal severities the earlier patient must be the larger tuple: Reverse turns that part round.
            Some((severity, name)) => waiting.push((severity, Reverse(arrival), name)),
            None => {
                // pop returns None when nobody is waiting: then there is nothing to do
                if let Some((_, _, name)) = waiting.pop() {
                    called.push(name.clone());
                }
            }
        }
    }
    called
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: each event is one push or one pop, O(log n). Total O(n log n) time, O(n) space.
// * The largest is on top, so the severity goes in as it is and the arrival number is reversed. In Python it is the
//   other way round.
// * Reverse<usize> compares the other way round. -arrival does not compile, because a usize has no sign.
// * The index of the event serves as the arrival number: it only has to grow, not to be free of gaps.
// * The heap holds references into `events` (&i32 and &String). References compare by the values behind them, and only
//   the names that are called get cloned.
// * Tuples compare from the left. No two arrival numbers are equal, so the names are never compared.
// <<< HIDE
