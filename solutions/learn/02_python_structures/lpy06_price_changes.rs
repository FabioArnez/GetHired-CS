// lpy06 · What Changed Between Two Price Lists?
//
// The order of the tuple: added, removed, changed.

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn price_changes(old: &[(String, i32)], new: &[(String, i32)]) -> (Vec<String>, Vec<String>, Vec<String>) {
    // >>> SOLUTION
    // name -> price, built once in O(n): every later question is one lookup
    let before: HashMap<&str, i32> = old.iter().map(|(name, price)| (name.as_str(), *price)).collect();
    let after: HashMap<&str, i32> = new.iter().map(|(name, price)| (name.as_str(), *price)).collect();
    let (mut added, mut removed, mut changed) = (Vec::new(), Vec::new(), Vec::new());
    for (name, price) in new {
        match before.get(name.as_str()) {
            None => added.push(name.clone()),
            Some(old_price) if old_price != price => changed.push(name.clone()),
            Some(_) => {} // the same price
        }
    }
    for (name, _) in old {
        if !after.contains_key(name.as_str()) {
            removed.push(name.clone());
        }
    }
    added.sort();
    removed.sort();
    changed.sort();
    (added, removed, changed)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) on average to find the three groups, then O(k log k) to sort a group of k names. O(n + m) space.
// * An iterator of pairs collects into a HashMap. That is Python's dict(old).
// * The keys are &str, views into the two lists, so building the maps clones no text. Only the answers own Strings.
// * With two HashSet<&str>, &after - &before is the difference and &after & &before the intersection, as in Python. The
//   operators need references and a type that can be cloned.
// * match with a guard (`Some(p) if p != price`) puts the three cases next to each other, and the compiler checks that
//   none is missing.
// * With BTreeMap the names come in order, and no sort is needed. Every step then costs O(log n).
// <<< HIDE
