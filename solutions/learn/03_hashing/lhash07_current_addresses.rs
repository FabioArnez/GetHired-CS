// lhash07 · Where Did the Page Go?
//
// The map is borrowed, and a set may borrow from it as well: its type is `HashSet<&String>`.
use std::collections::{HashMap, HashSet};

pub fn current_addresses(moved_to: &HashMap<String, String>) -> HashMap<String, String> {
    // 1. collect the successors: build a set `has_previous` of every address that a page was moved to.
    // >>> SOLUTION
    let has_previous: HashSet<&String> = moved_to.values().collect();
    // <<< SOLUTION
    let mut result = HashMap::new();
    for first in moved_to.keys() {
        // 2. skip what is not a start: go on to the next address if `first` has another address before it.
        // >>> SOLUTION
        if has_previous.contains(first) {
            continue;
        }
        // <<< SOLUTION
        let mut address = first;
        // 3. walk from the start to the end: afterwards `address` is where the page is now.
        // >>> SOLUTION
        while let Some(next) = moved_to.get(address) {
            address = next;
        }
        // <<< SOLUTION
        result.insert(first.clone(), address.clone());
    }
    result
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average for n moves, O(n) space.
// * The set holds references into the map, so no address is copied. The map is only borrowed and cannot change while
//   they exist, and the compiler checks that.
// * address is a reference that moves from string to string. Only the two ends of a chain are cloned, for the result.
// * while let asks and fetches with one lookup. contains_key followed by moved_to[address] needs two.
// <<< HIDE
