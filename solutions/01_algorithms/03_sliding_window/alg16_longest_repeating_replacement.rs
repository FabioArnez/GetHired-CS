// alg16 · Longest Repeating Character Replacement

pub fn character_replacement(s: &str, k: usize) -> usize {
    // >>> SOLUTION
    let s = s.as_bytes(); // only 'A'..='Z': one byte per letter, and bytes can be indexed
    let mut count = [0; 26]; // letter -> occurrences inside the window s[left..=right]
    let (mut left, mut best) = (0, 0);
    for right in 0..s.len() {
        count[(s[right] - b'A') as usize] += 1;
        // The window needs (length - most frequent count) changes.
        while right + 1 - left - count.iter().max().unwrap() > k {
            count[(s[left] - b'A') as usize] -= 1;
            left += 1;
        }
        best = best.max(right + 1 - left);
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(26 n) time, O(26) space.
// * All numbers here are usize. The subtractions are safe: a window is never shorter than the count of one letter.
//   When a difference can go below 0, move the term over instead: length > most + k.
// * iter().max() returns an Option, because a list may be empty. An array of 26 is not, so unwrap cannot fail.
// * `let s = s.as_bytes()` gives the name a new type (shadowing). It is common in Rust when the old value is not
//   needed any more.
// * s[right] - b'A' is a u8 and must become a usize to be an index. An index out of range panics: Rust never reads
//   memory outside the array.
// <<< HIDE
