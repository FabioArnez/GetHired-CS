// ldp03 · Ways to Pack a Rucksack
//
// The counts need more than 32 bits, so they are `u64`. The tests stay below 2^63.

pub fn count_packings(weights: &[usize], room: usize) -> u64 {
    // 1. what a cell means: ways[c] is the number of ways to choose among the items handled so far
    //    so that the chosen ones weigh at most c kilograms together.
    let mut ways: Vec<u64> = {
        // 3. where it starts: the row for "no item handled yet", with one cell for every capacity
        //    from 0 to room.
        // >>> SOLUTION
        vec![1; room + 1] // with no items there is one way for every capacity: choose nothing
        // <<< SOLUTION
    };
    // one item after the other
    for &w in weights {
        // 2. which cells it needs, and 4. the order: for every capacity c that the item fits into, combine
        //    "leave it" (the count the cell holds) with "take it" (the count of the cell w places to the
        //    left, as it was before this item). Walk the capacities in the direction that keeps it so.
        // >>> SOLUTION
        for c in (w..=room).rev() {
            ways[c] += ways[c - w]; // downwards: ways[c - w] does not contain this item yet
        }
        // <<< SOLUTION
    }
    ways[room] // 5. where the answer is: all items, the full capacity
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * room) time, O(room) space.
// * Counts can double with every item, so they leave a u32 after 32 items and a u64 after 64. A debug build panics
//   then, a release build goes on with a wrong number. checked_add tells you, and u128 moves the limit.
// * (w..=room).rev() is empty when w is larger than room, so an item that is too heavy needs no test. room..=w would
//   be empty for all the others: a range never counts down by itself.
// * ways[c] += ways[c - w] reads one cell and writes another one in the same line. For numbers the compiler accepts
//   that, because the value is copied first.
// <<< HIDE
