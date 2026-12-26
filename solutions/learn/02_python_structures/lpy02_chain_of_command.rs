// lpy02 · Chain of Command
//
// The entry of the person at the top is -1, so the numbers are `i32`. An index must be a `usize`.

pub fn chain_of_command(boss: &[i32], start: i32) -> Vec<i32> {
    // >>> SOLUTION
    let mut chain = Vec::new();
    let mut person = start;
    while person != -1 {
        chain.push(person); // collect at the end: O(1). insert(0, person) would shift the whole chain
        person = boss[person as usize];
    }
    chain.reverse(); // reverse once, O(k): the walk found the chain bottom-up
    chain
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(k) time and O(k) space for a chain of k people.
// * -1 as usize is a huge number, so a loop that misses its end panics (index out of bounds). In Python boss[-1] would
//   go on with the last person, without a word.
// * In Rust of your own, boss would be a &[Option<usize>] with None at the top. The walk is then
//   std::iter::successors(Some(start), |&p| boss[p]).collect::<Vec<_>>(), and only the reverse is left.
// * reverse works in place and returns (). chain.into_iter().rev().collect() makes a reversed vector as a value.
// * A recursion over 10^6 people may fill the stack, and that ends the whole program. The loop needs no stack.
// <<< HIDE
