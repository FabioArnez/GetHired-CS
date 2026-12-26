// lhash04 · Group Points by Diagonal

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn group_by_diagonal(points: &[(i32, i32)]) -> Vec<Vec<(i32, i32)>> {
    // >>> SOLUTION
    let mut groups: HashMap<i32, Vec<(i32, i32)>> = HashMap::new(); // row - col -> points on that diagonal
    for &(r, c) in points {
        groups.entry(r - c).or_default().push((r, c)); // a step down-right adds 1 to both, so r - c stays the same
    }
    groups.into_values().collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * entry(key).or_default() lends the vector of the key, and creates an empty one if the key is new.
// * into_values() takes the map apart and moves the vectors out. values().cloned() would copy every group.
// * A pair of integers is Copy, so &(r, c) takes both numbers out of the borrowed slice.
// * Tuples implement Hash, so a key of two parts such as (i32, i32) works without extra code. f64 does not.
// <<< HIDE
