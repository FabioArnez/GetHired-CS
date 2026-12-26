// alg07 · Longest Consecutive Sequence

// >>> HIDE
use std::collections::HashSet;

// <<< HIDE
pub fn longest_consecutive(nums: &[i32]) -> i32 {
    // >>> SOLUTION
    let present: HashSet<i32> = nums.iter().copied().collect();
    let mut best = 0;
    for &v in &present {
        // The set, not nums: a repeated run start must not repeat the walk.
        if present.contains(&(v - 1)) {
            continue; // v is inside a run; the walk from the run's start will count it
        }
        let mut end = v + 1;
        while present.contains(&end) {
            end += 1;
        }
        best = best.max(end - v);
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * collect builds the set because the type on the left asks for one. copied() turns the &i32 of iter() into i32.
// * Iterating over &present while calling present.contains is fine: both only read, and any number of shared borrows
//   may exist at once. Removing visited values inside the loop would not compile.
// * v - 1 overflows for i32::MIN. The limits of 10^9 rule that out; otherwise use i64 or checked_sub.
// * The default hash (SipHash with a random key) protects against inputs made to collide, at the price of some speed.
// <<< HIDE
