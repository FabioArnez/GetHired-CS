// alg19 · Valid Parentheses

pub fn is_valid(s: &str) -> bool {
    // >>> SOLUTION
    let mut expected = Vec::new(); // the closers we still wait for, the next one on top
    for c in s.chars() {
        match c {
            '(' => expected.push(')'),
            '[' => expected.push(']'),
            '{' => expected.push('}'),
            _ => {
                if expected.pop() != Some(c) {
                    return false; // the wrong closer, or nothing is open
                }
            }
        }
    }
    expected.is_empty() // what is left was opened but never closed
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * pop returns an Option, so `expected.pop() != Some(c)` covers both mistakes: a wrong closer (Some of another
//   character) and an empty stack (None).
// * A Vec is the stack of the standard library; there is no separate type for it.
// * chars() decodes UTF-8 and gives 4-byte values. s.bytes() with b'(' is a little faster and correct here, because
//   all brackets are ASCII.
// * match has no fall-through between its arms, and the compiler insists on the `_` arm for all other characters.
// <<< HIDE
