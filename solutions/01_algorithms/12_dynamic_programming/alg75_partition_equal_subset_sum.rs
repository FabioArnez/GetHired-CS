// alg75 · Partition Equal Subset Sum
//
// The numbers are positive, so they are `usize`.

pub fn can_partition(nums: &[usize]) -> bool {
    // >>> SOLUTION
    let total: usize = nums.iter().sum();
    if total % 2 != 0 {
        return false; // two equal halves need an even total
    }
    let target = total / 2;
    let mut reach = vec![false; target + 1]; // reach[s]: some subset of the numbers seen so far sums to s
    reach[0] = true; // the empty subset
    for &x in nums {
        for s in (x..=target).rev() {
            reach[s] |= reach[s - x]; // downwards: reach[s - x] is still the value from before x
        }
    }
    reach[target]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * S) time, O(S) space, with S = half of the total.
// * (x..=target).rev() is empty when x > target, so a number that is too large needs no test. Subtracting never goes
//   below zero either, because s starts at x.
// * sum needs to know its result type: write it on the variable, or as sum::<usize>().
// * Rust has no bitset in the standard library. A Vec<u64> with shifts does 64 sums per step; for totals below 128, one
//   u128 is enough: bits |= bits << x.
// * If the numbers came as i32, convert once per number (let x = x as usize), not in the inner loop.
// <<< HIDE
