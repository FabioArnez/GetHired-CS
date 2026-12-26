// alg68 · House Robber
//
// Rust has no recursion limit that raises an exception: a recursion that is too deep overflows the stack and ends the
// program. The aim stays the same, a loop.

pub fn rob(nums: &[i32]) -> i32 {
    // >>> SOLUTION
    // best: the largest total of all houses seen so far; before: the same without the last one of them.
    let (mut before, mut best) = (0, 0);
    for &x in nums {
        (before, best) = (best, best.max(before + x)); // skip this house, or take it and not the previous one
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * The right side of a tuple assignment is computed first, from the old values. No temporary variable is needed.
// * The same as a fold: nums.iter().fold((0, 0), |(before, best), &x| (best, best.max(before + x))).1
// * A stack overflow in Rust aborts the process. It is not a panic, so catch_unwind cannot stop it. Threads that you
//   start have 2 MB by default, and thread::Builder::stack_size changes that.
// * The total is at most 10^5 * 10^4 = 10^9, which fits in an i32.
// <<< HIDE
