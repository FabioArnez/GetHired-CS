// alg02 · Contains Duplicate
// >>> HIDE
use std::collections::HashSet;

// <<< HIDE
pub fn contains_duplicate(nums: &[i32]) -> bool {
    // >>> SOLUTION
    let mut seen = HashSet::new();
    for &x in nums {
        if !seen.insert(x) {
            return true; // x was there already: no need to look at the rest
        }
    }
    false
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * insert returns false when the value was already in the set, so one lookup both checks and stores.
// * The loop in one line: nums.iter().any(|x| !seen.insert(x)). any also stops at the first true.
// * Here the set holds copies of the numbers. For Strings, a HashSet<&str> that borrows from the input avoids clones.
// * Sorting alternative: nums.to_vec(), sort_unstable, then windows(2).any(|w| w[0] == w[1]). O(n log n). The copy is
//   needed because &[i32] cannot be changed.
// <<< HIDE
