// lheap05 · The Cut-off When Places Come and Go
//
// A vector has one type of element, so every event is a string here: "+", "-", or a score such as "50". A
// `BinaryHeap<i32>` has its largest number on top. With `Reverse` around the numbers the smallest is on top. So
// nothing has to be negated: write `Reverse(x)` when you push, and read the number of a `Reverse` as `.0`.

use std::cmp::Reverse;
use std::collections::BinaryHeap;

pub fn cutoffs(events: &[String]) -> Vec<Option<i32>> {
    let mut outside: BinaryHeap<i32> = BinaryHeap::new(); // the lower group, without a place: the highest on top
    let mut inside: BinaryHeap<Reverse<i32>> = BinaryHeap::new(); // the upper group, with a place: the lowest on top
    let mut places = 0;
    let mut notes = Vec::new();
    for event in events {
        match event.as_str() {
            "+" => places += 1,
            "-" => places -= 1,
            text => {
                let score: i32 = text.parse().unwrap(); // every other event is a whole number
                // 1. Enter on the right side: compare the score with the border and push it into its group.
                // >>> SOLUTION
                if inside.peek().is_some_and(|border| score > border.0) {
                    inside.push(Reverse(score));
                } else {
                    outside.push(score);
                }
                // <<< SOLUTION
            }
        }
        let want = places.min(outside.len() + inside.len()); // how many scores belong inside now
        if inside.len() < want {
            // 2a. One too few inside: move the item at the border in.
            // >>> SOLUTION
            if let Some(score) = outside.pop() {
                inside.push(Reverse(score));
            }
            // <<< SOLUTION
        } else if inside.len() > want {
            // 2b. One too many inside: move the item at the border out.
            // >>> SOLUTION
            if let Some(Reverse(score)) = inside.pop() {
                outside.push(score);
            }
            // <<< SOLUTION
        }
        notes.push(inside.peek().map(|border| border.0)); // 3. read the border
    }
    notes
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time per event, O(1) to read the cut-off, O(n) memory.
// * Reverse is part of the type, so a forgotten one is a compile error. The usual bug of the Python version, a
//   missing minus sign, cannot happen here.
// * peek().is_some_and(..) treats the empty group correctly without a separate test: no border, so the score goes
//   outside.
// * In 2a and 2b the heaps are never empty, so `outside.pop().unwrap()` would be right too. `if let` says the same
//   without a panic in the code.
// * An enum is cleaner than strings: enum Event { Add, Take, Score(i32) }. The match then has no case that can fail.
// * places is a usize, because it is compared with lengths. A "-" too many would panic in a debug build; the
//   statement excludes it.
// <<< HIDE
