// alg61 · Word Ladder

// >>> HIDE
use std::collections::{HashSet, VecDeque};

// <<< HIDE
pub fn ladder_length(begin_word: &str, end_word: &str, word_list: &[String]) -> i32 {
    // >>> SOLUTION
    let mut unvisited: HashSet<&[u8]> = word_list.iter().map(|word| word.as_bytes()).collect();
    let mut queue = VecDeque::from([(begin_word.as_bytes(), 1)]); // (word, words in the ladder that ends with it)
    while let Some((word, length)) = queue.pop_front() {
        if word == end_word.as_bytes() {
            return length; // never true if end_word is not in the list
        }
        // The neighbours: every letter at every position, if the result is a word nobody has reached.
        let mut candidate = word.to_vec();
        for i in 0..word.len() {
            for letter in b'a'..=b'z' {
                candidate[i] = letter;
                if let Some(next) = unvisited.take(candidate.as_slice()) {
                    queue.push_back((next, length + 1)); // taken out of the set: never queued twice
                }
            }
            candidate[i] = word[i];
        }
    }
    0
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(N * 26 * L^2) time for N words of length L (every candidate is hashed, which costs O(L)); O(N) extra
//   space, because the words themselves are only borrowed.
// * A String is UTF-8, so it cannot be indexed or changed at position i. For lowercase ASCII, work on the bytes.
// * take removes a value from the set and returns it: here the slice that lives in word_list. The queue can keep it,
//   while candidate is overwritten again and again.
// * A set of &[u8] can be asked with any &[u8] (the Borrow trait): one buffer per word, no new String per try.
// * With wildcard buckets (HashMap<String, Vec<&str>>, "h*t" -> hot, hit), remove(&pattern) hands over the Vec, so each
//   bucket is read once. O(N * L^2) without the factor 26, but it needs memory for all the patterns.
// * HashMap and HashSet use SipHash, which is slow for short keys. A faster hasher is a type parameter away.
// <<< HIDE
