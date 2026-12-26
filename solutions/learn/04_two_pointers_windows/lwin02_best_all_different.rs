// lwin02 · Largest Sum of k Different Values in a Row
//
// A sum can be larger than an `i32` holds, so the answer is an `Option<i64>`.

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn best_all_different(nums: &[i32], k: usize) -> Option<i64> {
    // >>> SOLUTION
    let mut counts: HashMap<i32, i32> = HashMap::new(); // value -> copies in the window
    let mut total = 0;
    let mut best: Option<i64> = None;
    for (i, &entering) in nums.iter().enumerate() {
        *counts.entry(entering).or_insert(0) += 1; // add the entering item, to both parts of the state
        total += i64::from(entering);
        if i >= k {
            let leaving = nums[i - k]; // take off the leaving item, from both parts
            let count = counts.get_mut(&leaving).unwrap();
            *count -= 1;
            if *count == 0 {
                counts.remove(&leaving); // a count of zero must go, or len() is too large
            }
            total -= i64::from(leaving);
        }
        // from i = k - 1 on the window holds k values. Before that it cannot hold k different ones.
        if counts.len() == k {
            best = best.max(Some(total));
        }
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(k) extra space. A new set for every stretch is O(n * k).
// * None is smaller than every Some, so best.max(Some(total)) also handles the first window. The same line with min
//   would stay None for ever.
// * One loop instead of two: the window fills up during the first k rounds. nums[..k] would panic for k > n; here that
//   case needs no test, because the map never reaches k keys.
// * count borrows the map for a change. The borrow ends with its last use, in the if, so remove is allowed after it.
// * 40 000 values of up to 100 000 add up to more than 3 * 10^9, more than an i32 holds.
// <<< HIDE
