// alg01 · Two Sum
//
// Values and target need 64 bits, so they are `i64`. The answer is `vec![i, j]`, as indices (`usize`).

// >>> HIDE
use std::collections::HashMap;

// <<< HIDE
pub fn two_sum(nums: &[i64], target: i64) -> Vec<usize> {
    // >>> SOLUTION
    let mut seen: HashMap<i64, usize> = HashMap::new(); // value -> index where we saw it
    for (j, &x) in nums.iter().enumerate() {
        if let Some(&i) = seen.get(&(target - x)) {
            return vec![i, j];
        }
        seen.insert(x, j); // store after the check, so an element never pairs with itself
    }
    panic!("no pair sums to target")
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average, O(n) space.
// * `for (j, &x)` copies the number out of the reference; without the & you have x: &i64.
// * get borrows the key and returns Option<&usize>: the borrow ends with the if let, so insert is allowed after it.
// * Real code would return Option<(usize, usize)> instead of panicking when there is no pair.
// * HashMap uses SipHash, which resists attacks but is not the fastest; HashMap::with_capacity(n) avoids rehashing.
// <<< HIDE
