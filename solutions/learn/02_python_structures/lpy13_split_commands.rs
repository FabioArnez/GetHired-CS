// lpy13 · Cut a Stream into Commands
//
// `sizes[&kind]` reads the value of a key. The index of a map is a reference.
use std::collections::HashMap;

pub fn split_commands(stream: &[i32], sizes: &HashMap<i32, usize>) -> Vec<Vec<i32>> {
    let mut commands = Vec::new();
    let mut i = 0; // the first kind stands at position 0
    while i < stream.len() {
        let kind = stream[i]; // 1. read the kind
        // 2. take the whole command, the kind and its numbers, and append it to `commands`.
        // >>> SOLUTION
        let end = i + 1 + sizes[&kind];
        commands.push(stream[i..end].to_vec());
        // <<< SOLUTION
        // 3. jump to the next kind.
        // >>> SOLUTION
        i = end;
        // <<< SOLUTION
    }
    commands
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and O(n) space for n integers: every integer is copied once, and `i` only moves forwards.
// * stream[i..end] is a view and copies nothing; to_vec makes the copy. A function that returns Vec<&[i32]> would need
//   no copy at all: the commands are then loans from the stream.
// * In a damaged stream `end` may lie behind the end of the slice. Python's slice is then too short, and here the
//   program panics. stream.get(i..end) returns an Option instead.
// * sizes[&kind] panics for an unknown kind. sizes.get(&kind) returns an Option.
// * split_at(n) cuts a slice in two in O(1). `let (command, rest) = stream.split_at(n);` and then `stream = rest;` is
//   the same walk without an index.
// <<< HIDE
