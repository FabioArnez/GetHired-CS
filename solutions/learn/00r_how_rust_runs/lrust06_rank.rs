// lrust06 · Rank by Points, Then by Name
pub fn ranked(results: &[(String, i32)]) -> Vec<String> {
    // >>> SOLUTION
    let mut ordered: Vec<&(String, i32)> = results.iter().collect(); // sort references: no name is copied for it
    ordered.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    ordered.into_iter().map(|(name, _)| name.clone()).collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) comparisons, O(n) extra space.
// * b before a turns the order of the points around. then_with looks at the names only when the points are equal.
// * sort_by_key(|p| (Reverse(p.1), p.0.clone())) also works, but it clones a name for every comparison.
// * sort is stable, sort_unstable is a little faster and needs no extra memory. All names differ, so both are right.
// <<< HIDE
