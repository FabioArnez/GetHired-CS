// lpy05 · Where Does Each One First Appear?
use std::collections::HashMap;

pub fn first_positions(items: &[String], queries: &[String]) -> Vec<i32> {
    let mut first_at: HashMap<&str, i32> = HashMap::new(); // 1. the lookup table: item -> its first position
    for (i, item) in items.iter().enumerate() {
        // 2. build the table in one pass over the items
        // 3. store position i for this item, unless the item already has a position (an earlier one).
        // >>> SOLUTION
        first_at.entry(item).or_insert(i as i32); // does nothing if the key is there
        // <<< SOLUTION
    }
    let mut answers = Vec::new();
    for query in queries {
        // 4. one lookup per query: no searching
        // 5. append the position stored for this query, or -1 if the query is not a key of the table.
        // >>> SOLUTION
        answers.push(first_at.get(query.as_str()).copied().unwrap_or(-1));
        // <<< SOLUTION
    }
    answers
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + q) time on average, O(d) extra space for d distinct items.
// * entry(key).or_insert(value) is Python's setdefault. insert(key, value) replaces the old value and returns it as an
//   Option, so with insert the table holds the last position.
// * get returns Option<&i32>. copied() turns it into Option<i32>, and unwrap_or(-1) gives the default.
// * The keys are &str: views into the caller's strings, which live longer than the table. HashMap<String, i32> would
//   need a clone of every item.
// * An idiomatic answer is Vec<Option<usize>>. The caller could not use "not found" as an index by mistake.
// <<< HIDE
