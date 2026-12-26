// alg72 · Word Break

// >>> HIDE
use std::collections::HashSet;

// <<< HIDE
pub fn word_break(s: &str, words: &[String]) -> bool {
    // >>> SOLUTION
    let vocab: HashSet<&str> = words.iter().map(String::as_str).collect();
    let longest = words.iter().map(String::len).max().unwrap_or(0);
    let mut ok = vec![false; s.len() + 1]; // ok[i]: the first i characters can be split into words
    ok[0] = true; // zero characters need zero pieces
    for i in 1..=s.len() {
        // The last piece has len characters, and everything before it can be split.
        ok[i] = (1..=longest.min(i)).any(|len| ok[i - len] && vocab.contains(&s[i - len..i]));
    }
    ok[s.len()]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * L) pieces are looked up, each hashed in O(L): O(n * L^2) character steps. O(n + words) space.
// * The set holds &str that borrow from words. No text is copied, and the compiler guarantees that words outlives it.
// * &s[a..b] is a view and costs O(1). It panics when a or b falls inside a character, which cannot happen with
//   lowercase letters. For any text, work on bytes and a HashSet<&[u8]>.
// * A HashSet<String> can also be asked with a &str: contains accepts the borrowed form of the key.
// * any stops at the first true, like the break of a loop.
// * With strip_prefix you can walk forward instead: for a reachable position i, s[i..].strip_prefix(w) tells whether w
//   comes next.
// <<< HIDE
