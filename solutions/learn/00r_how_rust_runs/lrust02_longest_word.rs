// lrust02 · Longest Word
//
// The words are borrowed, the answer is a `String` of its own.

pub fn longest_word(words: &[String]) -> String {
    // >>> SOLUTION
    let mut best = "";
    for w in words {
        if w.len() > best.len() {
            best = w; // a loan, not a copy
        }
    }
    best.to_string() // the only copy
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, and one copied word.
// * `best = w.clone()` in the loop is correct too, but it copies a word at every improvement.
// * `best` is a &str and w a &String: the compiler turns one into the other where it is needed.
// * words.iter().max_by_key(|w| w.len()) returns the LAST of several longest words. Go through .rev() to get the first.
// * The function could return a &str borrowed from `words` instead of a String, and copy nothing at all.
// <<< HIDE
