// alg23 · Minimum Remove to Make Valid Parentheses

pub fn min_remove_to_make_valid(s: &str) -> String {
    // >>> SOLUTION
    let mut keep = vec![true; s.len()];
    let mut open = Vec::new(); // indices of '(' not matched yet
    for (i, c) in s.char_indices() {
        match c {
            '(' => open.push(i),
            ')' => {
                // Matches the most recent open '('. If there is none, this ')' can never be matched.
                if open.pop().is_none() {
                    keep[i] = false;
                }
            }
            _ => {}
        }
    }
    for i in open {
        keep[i] = false; // openers never closed
    }
    s.char_indices().filter(|&(i, _)| keep[i]).map(|(_, c)| c).collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * String::remove(i) moves everything behind i, so one call per bracket is O(n^2).
// * char_indices gives byte positions, and keep has one flag per byte: the two fit together for any text.
//   chars().enumerate() counts characters, which is the same only for ASCII.
// * open.pop().is_none() tests and removes in one step; the pop is the match.
// * An iterator of chars can be collected into a String. `for i in open` consumes the Vec, which is not needed again.
// <<< HIDE
