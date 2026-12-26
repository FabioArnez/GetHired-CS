// lrust05 · Group Words by Length
use std::collections::HashMap;

pub fn words_by_length(words: &[String]) -> HashMap<usize, Vec<String>> {
    let mut groups: HashMap<usize, Vec<String>> = HashMap::new();
    for w in words {
        // >>> SOLUTION
        groups.entry(w.len()).or_default().push(w.clone());
        // <<< SOLUTION
    }
    groups
}

// >>> HIDE
// Notes
// -----
// Complexity: O(total length) time on average, because every word is cloned once.
// * or_default() is or_insert_with(Vec::new) for a vector: an empty one when the key is new.
// * The words are only borrowed, so the map needs clones. HashMap<usize, Vec<&str>> would borrow them instead.
// * insert(key, vec![w]) would replace the group of an existing key. It returns the old value as an Option.
// <<< HIDE
