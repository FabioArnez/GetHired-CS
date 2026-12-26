// lhash03 · Count the Pairs of Equal Values
//
// The answer can be larger than an `i32` holds, so the function returns an `i64`.
use std::collections::HashMap;

pub fn equal_pairs(nums: &[i32]) -> i64 {
    let mut counts: HashMap<i32, i64> = HashMap::new(); // 1. create the memory: value -> copies seen so far
    let mut pairs = 0;
    for &x in nums {
        // 2. walk the input once
        // 3. ask the memory first: every earlier copy of x makes one pair with this x.
        // >>> SOLUTION
        pairs += counts.get(&x).copied().unwrap_or(0);
        // <<< SOLUTION
        // 4. then remember the current value: there is one more copy of x now.
        // >>> SOLUTION
        *counts.entry(x).or_insert(0) += 1;
        // <<< SOLUTION
    }
    pairs
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(m) space for m distinct values.
// * get returns Option<&i64>. copied() makes it an Option<i64>, and unwrap_or(0) gives the 0 of a new value.
// * One lookup is enough: let seen = counts.entry(x).or_insert(0); pairs += *seen; *seen += 1;
// * 100 000 equal values make about 5 * 10^9 pairs, more than an i32 holds. The counts are i64 too, because Rust adds
//   only numbers of the same type: with HashMap<i32, i32> the sum would need i64::from(count).
// <<< HIDE
