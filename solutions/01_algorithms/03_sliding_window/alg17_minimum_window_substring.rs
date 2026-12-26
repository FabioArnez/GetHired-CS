// alg17 · Minimum Window Substring
//
// The strings may contain any character, not only ASCII. A `&str` cannot be indexed by character: use `s.chars()`, or
// collect it into a `Vec<char>`.

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn min_window(s: &str, t: &str) -> String {
    // >>> SOLUTION
    let s: Vec<char> = s.chars().collect();
    let mut need: HashMap<char, i32> = HashMap::new(); // how many more the window needs (negative = surplus)
    let mut missing = 0; // characters of t that the window still lacks
    for ch in t.chars() {
        *need.entry(ch).or_insert(0) += 1;
        missing += 1;
    }
    let mut best: Option<&[char]> = None;
    let mut left = 0;
    for right in 0..s.len() {
        let entering = need.entry(s[right]).or_insert(0);
        if *entering > 0 {
            missing -= 1; // this copy was needed
        }
        *entering -= 1;
        while missing == 0 {
            // The window is valid: record it, then try to shrink it.
            let window = &s[left..=right];
            if best.is_none_or(|b| window.len() < b.len()) {
                best = Some(window);
            }
            let leaving = need.entry(s[left]).or_insert(0);
            *leaving += 1;
            if *leaving > 0 {
                missing += 1; // we dropped a copy that the window needed
            }
            left += 1;
        }
    }
    best.unwrap_or_default().iter().collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(s) + len(t)) time, O(len(s)) space for the Vec<char>.
// * Option<&[char]> says "no window yet" in the type: no length that stands for infinity. A slice is a pointer and a
//   length, so recording a window copies nothing.
// * For ASCII, work on as_bytes() with [i32; 256]: no Vec, no hashing, and several times faster. Ask which it is.
// * entry gives a &mut into the map. The compiler ends that borrow after its last use, so the next entry call is
//   fine.
// * Returning &str instead of String would avoid the copy at the end. Then the signature needs a lifetime:
//   fn min_window<'a>(s: &'a str, t: &str) -> &'a str, because the answer borrows from s and not from t.
// <<< HIDE
