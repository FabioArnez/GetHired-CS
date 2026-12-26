// lhash02 · A Value and Its Double
//
// The answer is `Some([i, j])` or `None`. The values lie between -10^9 and 10^9.

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn value_and_double(nums: &[i32]) -> Option<[usize; 2]> {
    // >>> SOLUTION
    let mut seen_at: HashMap<i32, usize> = HashMap::new(); // value -> a position where it was seen
    for (j, &x) in nums.iter().enumerate() {
        if let Some(&i) = seen_at.get(&(2 * x)) {
            return Some([i, j]);
        }
        if x % 2 == 0
            && let Some(&i) = seen_at.get(&(x / 2))
        {
            return Some([i, j]);
        }
        seen_at.insert(x, j); // after the questions, so a single 0 never pairs with itself
    }
    None
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * get returns an Option with a reference to the position. The pattern Some(&i) copies the number out of it.
// * `if condition && let Some(..) = ..` needs the 2024 edition. Before that, write two nested ifs.
// * `where` is a keyword in Rust, so the map needs another name than in the lesson.
// * 2 * x fits in an i32 up to about 1.07 * 10^9. Beyond that the program would panic: use i64 for the key.
// <<< HIDE
