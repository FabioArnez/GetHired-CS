// alg04 · Group Anagrams
// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn group_anagrams(words: Vec<String>) -> Vec<Vec<String>> {
    // >>> SOLUTION
    let mut groups: HashMap<[u8; 26], Vec<String>> = HashMap::new();
    for w in words {
        let mut key = [0u8; 26];
        for b in w.bytes() {
            key[(b - b'a') as usize] += 1;
        }
        groups.entry(key).or_default().push(w); // w moves into its group: nothing is copied
    }
    groups.into_values().collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * L) with the count key; O(n * L log L) with the sorted word as the key.
// * An array of numbers can be hashed and compared, so [u8; 26] is a key as it stands.
// * entry(key).or_default() is Python's defaultdict: it looks the key up once and creates the empty Vec if needed.
// * `for w in words` takes the Strings out of the vector. With words: &[String] you would have to clone each one.
// <<< HIDE
