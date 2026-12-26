// alg03 · Valid Anagram

pub fn is_anagram(s: &str, t: &str) -> bool {
    // >>> SOLUTION
    if s.len() != t.len() {
        return false;
    }
    let mut counts = [0i32; 26];
    for b in s.bytes() {
        counts[(b - b'a') as usize] += 1;
    }
    for b in t.bytes() {
        counts[(b - b'a') as usize] -= 1;
    }
    counts == [0; 26]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space (26 numbers).
// * The input is ASCII, so bytes() is enough. chars() decodes UTF-8, which costs a little and gains nothing here.
// * b - b'a' is a u8. For a byte below 'a' it panics in a debug build and wraps around in a release build, so check
//   untrusted input first.
// * An index must be a usize: the cast is explicit in Rust.
// * For any alphabet: a HashMap<char, i32> over chars(). The check of len(), which counts bytes, stays correct,
//   because anagrams consist of the same characters and so of the same number of bytes.
// * Sorting needs a Vec<char> or Vec<u8> first: a &str cannot be sorted in place.
// <<< HIDE
