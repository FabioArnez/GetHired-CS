// lstk01 · Undo the Last Change
//
// All tuples in a vector have one type, so an "undo" comes with an empty key and the value 0:
// `("undo", "", 0)`, with a `String` for each text.
use std::collections::HashMap;

pub fn apply_commands(settings: &HashMap<String, i32>, commands: &[(String, String, i32)]) -> HashMap<String, i32> {
    let mut current = settings.clone(); // a copy, so that the caller's map stays as it was
    let mut history: Vec<(String, i32)> = Vec::new(); // the changes that can still be taken back
    for (kind, key, value) in commands {
        // 1. walk the input once
        if kind == "set" {
            // 2. Push what opens. A change is open until it is taken back. Push what an undo will need:
            //    the key, and the value that the setting has now, before the change.
            // >>> SOLUTION
            history.push((key.clone(), current[key]));
            // <<< SOLUTION
            current.insert(key.clone(), *value);
        } else {
            // 3. A closer pops what it needs. Take the most recent open change off the stack and put the old
            //    value back. Check first: an undo with nothing to take back does nothing.
            // >>> SOLUTION
            if let Some((name, old)) = history.pop() {
                current.insert(name, old);
            }
            // <<< SOLUTION
        }
    }
    // 4. At the end, the stack holds the changes that were never taken back. Nothing asks for them here.
    current
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per command on average, O(n) time in all. O(n) space.
// * pop returns an Option, so if let does the check and the pop in one step.
// * insert returns the old value as an Option. So one line does the push and the change:
//   let old = current.insert(key.clone(), *value).unwrap(); and then history.push((key.clone(), old));
// * The keys can be borrowed from commands instead of cloned: Vec<(&String, i32)>. commands lives longer than history.
// * The usual type for commands of different shapes is enum Command { Set(String, i32), Undo }, read with match. The
//   compiler then checks that no kind of command is forgotten.
// <<< HIDE
