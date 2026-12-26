// lhash01 · First Value Whose Opposite Came Earlier

// >>> HIDE
use std::collections::HashSet;

// <<< HIDE
pub fn first_opposite(nums: &[i32]) -> Option<i32> {
    // 1. create the memory
    // >>> SOLUTION
    let mut seen = HashSet::new();
    // <<< SOLUTION
    // 2. walk the input once
    for &x in nums {
        // 3. ask the memory first: was the opposite of x seen earlier? If so, return Some(x).
        // 4. then remember the current value.
        // >>> SOLUTION
        if seen.contains(&-x) {
            return Some(x);
        }
        seen.insert(x);
        // <<< SOLUTION
    }
    None
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * contains wants a reference to the value it looks for: &-x is a reference to the opposite.
// * The type HashSet<i32> is not written anywhere: the compiler sees it in the first insert.
// * insert returns false if the value was there already. That answers "seen before?" for equal values in one step,
//   but here the question is about another value than the one you add.
// <<< HIDE
