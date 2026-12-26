// lrec04 · Plus or Minus

// >>> HIDE
/// The promise: the number of ways to sign all numbers of `nums` so that they add up to `target`.
fn ways_from(nums: &[i32], target: i32) -> i32 {
    let Some((&first, rest)) = nums.split_first() else {
        return if target == 0 { 1 } else { 0 }; // base case: a leaf that hit the target is one way
    };
    let plus = ways_from(rest, target - first); // choice 1: + first, the rest must make up the difference
    let minus = ways_from(rest, target + first); // choice 2: - first
    plus + minus // one step: the ways of both branches
}

// <<< HIDE
pub fn count_sign_ways(nums: &[i32], target: i32) -> i32 {
    // >>> SOLUTION
    ways_from(nums, target)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(2^n) time for 2^(n+1) - 1 calls, O(n) stack. With n <= 16 that is 131,071 calls.
// * split_first returns the first number and a slice of the others. A slice is a pointer and a length, so passing
//   `rest` costs as little as passing a position. In fact count_sign_ways could call itself, without a second
//   function.
// * A version with a position `i` is just as good, and it is the one to choose when you want to remember the answers
//   for each pair (i, target).
// * A closure cannot call itself. For a helper that no one else needs, write a `fn` inside the function. It sees no
//   variables from outside, so pass what it needs.
// * There are 2^n rows of signs, and a target of 0 with n zeros counts them all. From n = 31 on, the count needs an
//   i64.
// <<< HIDE
