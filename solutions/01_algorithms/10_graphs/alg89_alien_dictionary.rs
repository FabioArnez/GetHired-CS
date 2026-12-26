// alg89 · Alien Dictionary

// >>> HIDE
use std::collections::{BTreeMap, BTreeSet, VecDeque};

// <<< HIDE
pub fn alien_order(words: &[String]) -> String {
    // >>> SOLUTION
    // Every letter that appears is a node, even if no rule mentions it.
    let mut after: BTreeMap<char, BTreeSet<char>> = BTreeMap::new(); // the letters that must come later than the key
    let mut missing: BTreeMap<char, usize> = BTreeMap::new(); // letters that must come first and are not placed yet
    for ch in words.iter().flat_map(|word| word.chars()) {
        after.entry(ch).or_default();
        missing.entry(ch).or_default();
    }

    // Only ADJACENT pairs are needed: the other constraints follow from them.
    for pair in words.windows(2) {
        let (a, b) = (&pair[0], &pair[1]);
        match a.chars().zip(b.chars()).find(|(x, y)| x != y) {
            Some((x, y)) => {
                if after.entry(x).or_default().insert(y) {
                    *missing.entry(y).or_default() += 1; // count a repeated rule only once
                }
            }
            // No difference: one word is a prefix of the other, and the shorter one must come first.
            None if a.len() > b.len() => return String::new(),
            None => {}
        }
    }

    // Kahn's algorithm: repeatedly take a letter that no remaining letter must precede.
    let mut ready: VecDeque<char> = missing.iter().filter(|&(_, &count)| count == 0).map(|(&ch, _)| ch).collect();
    let mut order = String::new();
    while let Some(ch) = ready.pop_front() {
        order.push(ch);
        for next in &after[&ch] {
            let count = missing.get_mut(next).unwrap(); // every letter has an entry
            *count -= 1;
            if *count == 0 {
                ready.push_back(*next);
            }
        }
    }
    // Letters on (or behind) a cycle are never ready.
    if order.len() == after.len() { order } else { String::new() }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(C + U) time for C characters and U letters (U <= 26, so the maps count as constant), O(U + rules)
//   space.
// * zip stops at the shorter word, and find gives the first difference or None: the three cases of the comparison
//   become the three arms of match.
// * windows(2) yields all adjacent pairs, and nothing at all when there is only one word.
// * insert on a set returns true if the value is new, so a repeated rule is not counted twice.
// * BTreeMap makes the result the same in every run. HashMap starts with a random seed, so the order of its keys, and
//   with it the answer, may change from run to run.
// * order.len() counts bytes. That equals the number of letters only because they are ASCII; else use chars().count().
// <<< HIDE
