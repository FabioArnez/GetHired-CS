// lgraph08 · Earliest Finishing Times

use std::collections::HashMap;
// >>> HIDE
use std::collections::VecDeque;
// <<< HIDE

pub fn earliest_finish(duration: &HashMap<String, i32>, before: &[(String, String)]) -> Option<HashMap<String, i32>> {
    // >>> SOLUTION
    let mut adj: HashMap<&str, Vec<&str>> = HashMap::new();
    let mut indegree: HashMap<&str, i32> = HashMap::new();
    for (first, later) in before {
        adj.entry(first).or_default().push(later); // the arrow first -> later
        *indegree.entry(later).or_insert(0) += 1; // 1. count the in-degrees while the arrows are built
    }
    // 2. collect what waits for nothing: these tasks are the head of no arrow
    let mut queue: VecDeque<&str> =
        duration.keys().map(String::as_str).filter(|t| !indegree.contains_key(t)).collect();
    let mut start: HashMap<&str, i32> = HashMap::new(); // the latest finish seen so far among the tasks it waits for
    let mut finish = HashMap::new();
    // 3. take one: everything it waits for is finished, so its start is final
    while let Some(t) = queue.pop_front() {
        let end = start.get(t).unwrap_or(&0) + duration[t];
        finish.insert(t.to_string(), end);
        for &next in adj.get(t).into_iter().flatten() {
            let begin = start.entry(next).or_insert(0);
            *begin = end.max(*begin); // on every arrow, not only on the one that frees the task
            if let Some(count) = indegree.get_mut(next) {
                *count -= 1; // 4. lower the count
                if *count == 0 {
                    queue.push_back(next); // 5. collect what has become free
                }
            }
        }
    }
    (finish.len() == duration.len()).then_some(finish) // fewer taken than exist: a cycle
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time on average, O(V + E) space.
// * All the maps for the work borrow the names as &str. Only the answer owns Strings.
// * `adj.get(t).into_iter().flatten()` walks over the list if there is one, and over nothing for a task that no other
//   task waits for. `if let Some(list) = adj.get(t)` with a loop inside says the same.
// * entry gives a &mut to the value, so the number is read and written with a star: *begin.
// * condition.then_some(value) gives Some(value) if the condition is true and None otherwise.
// <<< HIDE
