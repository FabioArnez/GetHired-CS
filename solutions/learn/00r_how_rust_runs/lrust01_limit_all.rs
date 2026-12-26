// lrust01 · Limit Every Value
//
// `&mut [i32]` lends you the caller's elements: you may change them, but not add or remove any.

pub fn limit_each(nums: &mut [i32], top: i32) {
    // Write the loop: how do you get at the elements themselves, and not at copies?
    // >>> SOLUTION
    for x in nums.iter_mut() {
        if *x > top {
            *x = top;
        }
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * `for &x in nums.iter()` copies every number out: a change of x would be lost, and the compiler asks for `mut`.
// * `*x = (*x).min(top);` says the same in one step.
// * `for x in nums` works too: for a `&mut [i32]` it means iter_mut().
// * Take `&mut Vec<i32>` only when the function changes the length. A slice accepts vectors and arrays.
// <<< HIDE
