// lgraph07 · Tasks That Can Start Now

use std::collections::{HashMap, HashSet};

pub fn can_start(adj: &HashMap<String, Vec<String>>, finished: &HashSet<String>) -> Vec<String> {
    // 1. count, for every task, the unfinished tasks it waits for
    let mut waiting: HashMap<&str, i32> = adj.keys().map(|t| (t.as_str(), 0)).collect();
    for (t, later) in adj {
        for next in later {
            // the arrow t -> next holds next back only while t is not finished: count it only then.
            // >>> SOLUTION
            if !finished.contains(t) {
                *waiting.entry(next).or_insert(0) += 1;
            }
            // <<< SOLUTION
        }
    }
    let mut ready: Vec<String> = vec![];
    for t in adj.keys() {
        // 2. collect what waits for nothing: a task can start if it waits for nothing and is not finished itself.
        // >>> SOLUTION
        if waiting[t.as_str()] == 0 && !finished.contains(t) {
            ready.push(t.clone());
        }
        // <<< SOLUTION
    }
    ready.sort();
    ready
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) for the count, plus O(V log V) for sorting the answer.
// * The keys of `waiting` are &str that borrow from `adj`: nothing is copied for the count. Only the answer owns its
//   strings, so clone is needed there.
// * `waiting[next] += 1` does not compile: a HashMap can be read with [], not changed. Use entry or get_mut.
// * HashSet<String> can be asked with a &String or a &str. A lookup never needs a new String.
// * The order of a HashMap changes from run to run, so the sort at the end is needed.
// <<< HIDE
