// lgreedy02 · Pieces Without Shared Letters
//
// A `&str` is a row of bytes in UTF-8. The tests use ASCII characters only, so one byte is one character.

pub fn piece_lengths(s: &str) -> Vec<usize> {
    // >>> SOLUTION
    let mut last = [0; 256];
    for (i, b) in s.bytes().enumerate() {
        last[b as usize] = i; // later occurrences overwrite earlier ones
    }

    let mut lengths = vec![];
    let mut start = 0; // where the current piece began
    let mut reach = 0; // the current piece must go at least this far
    for (i, b) in s.bytes().enumerate() {
        reach = reach.max(last[b as usize]); // push the reach
        if i == reach {
            lengths.push(i - start + 1); // nothing in the piece occurs further right: cut here
            start = i + 1;
        }
    }
    lengths
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space: a table of 256 numbers, whatever the string.
// * An array has no index of type u8: b as usize is needed. A table of 256 places cannot be left by a u8, so the
//   compiler can drop the bounds check.
// * For text with other characters: s.chars().enumerate() and a HashMap<char, usize>. Do not mix it with
//   char_indices, which counts bytes: then the lengths would be too large.
// * s.chars().nth(i) in a loop is O(n) per call, because characters have different lengths in UTF-8. Bytes can be
//   read by position in O(1).
// * s.rfind(c) inside the second loop gives the same answers, but it searches the string again for every character:
//   O(n^2).
// <<< HIDE
