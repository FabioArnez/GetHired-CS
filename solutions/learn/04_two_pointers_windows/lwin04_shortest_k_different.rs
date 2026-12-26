// lwin04 · Shortest Stretch With k Different Values

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn shortest_k_different(nums: &[i32], k: usize) -> usize {
    // >>> SOLUTION
    let mut counts: HashMap<i32, i32> = HashMap::new(); // the window state: value -> copies inside the window
    let mut left = 0;
    let mut best = usize::MAX; // longer than any stretch, so it means "nothing found yet"
    for (right, &x) in nums.iter().enumerate() {
        *counts.entry(x).or_insert(0) += 1; // 1. grow
        while counts.len() >= k {
            // 2. while the window is valid:
            best = best.min(right + 1 - left); // record it,
            let count = counts.get_mut(&nums[left]).unwrap(); // then shrink
            *count -= 1;
            if *count == 0 {
                counts.remove(&nums[left]); // or len() would count a value that has left
            }
            left += 1;
        }
    }
    if best == usize::MAX { 0 } else { best } // MAX: no window was ever valid
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average. Space: one key per different value in the window.
// * get_mut gives a way to change the count in the map. unwrap is right here: the value at left is inside the window,
//   so it has a count. If the program panics on that line, the window state is wrong.
// * best can be an Option<usize> instead of usize::MAX. Then the last line is best.unwrap_or(0).
// * right + 1 - left never goes below 0, because the window is not empty when it is recorded.
// * The loop stops by itself: k is at least 1, and an empty map has the length 0.
// <<< HIDE
