// alg15 · Longest Substring Without Repeating Characters
//
// s may contain any character, not only ASCII: go over s.chars(), not over its bytes.

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn length_of_longest_substring(s: &str) -> usize {
    // >>> SOLUTION
    let mut last: HashMap<char, usize> = HashMap::new(); // character -> the last index where we saw it
    let (mut left, mut best) = (0, 0); // invariant: characters left..=right have no repeat
    for (right, ch) in s.chars().enumerate() {
        if let Some(seen) = last.insert(ch, right) {
            left = left.max(seen + 1); // only a copy inside the window moves left
        }
        best = best.max(right + 1 - left);
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(min(n, alphabet)) space.
// * A &str cannot be indexed with s[i]: it is UTF-8, and character i does not start at byte i. chars() decodes it.
// * insert returns the old value, so one call both looks up and stores.
// * right - left + 1 is safe, but right + 1 - left is the safer habit with usize: it cannot go below 0 halfway.
// <<< HIDE
