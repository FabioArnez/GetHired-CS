// lhash08 · The Best Treasure Trail

// >>> HIDE
use std::collections::HashSet;
// <<< HIDE
use std::collections::HashMap;

pub fn best_trail(points: &HashMap<String, i32>, leads_to: &HashMap<String, String>) -> i32 {
    // >>> SOLUTION
    let has_previous: HashSet<&String> = leads_to.values().collect(); // 1. collect the successors
    let mut best: Option<i32> = None; // not 0: every trail may have a negative score
    for (first, &value) in points {
        // points, not leads_to: a clue without a link is a trail of one
        if has_previous.contains(first) {
            continue; // 2. skip what is not a start
        }
        let mut clue = first;
        let mut total = value;
        while let Some(next) = leads_to.get(clue) {
            clue = next; // 3. walk from the start to the end
            total += points[clue];
        }
        best = Some(best.map_or(total, |b| b.max(total)));
    }
    best.unwrap() // there is at least one clue, so there is at least one trail
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average for n clues, O(n) space.
// * points[clue] reads a map with the index syntax and panics if the key is missing. Here every clue has points.
//   It only reads: points[clue] = 3 does not compile, use insert or entry.
// * clue is a &String that moves from clue to clue, so no name is cloned.
// * best = best.max(Some(total)) is shorter: None is smaller than every Some. For a minimum that trick fails.
// * let mut best = i32::MIN; is the other usual start value.
// <<< HIDE
