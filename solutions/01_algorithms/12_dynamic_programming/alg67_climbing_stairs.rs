// alg67 · Climbing Stairs
//
// The answer for `n` = 90 is about 4.7 * 10^18. That is too large for `u32`, but it fits in `u64`, so no big integers
// are needed.

pub fn climb_stairs(n: u32) -> u64 {
    // >>> SOLUTION
    let (mut prev, mut cur) = (1, 1); // ways(0), ways(1)
    for _ in 2..=n {
        (prev, cur) = (cur, prev + cur); // the last move was one step or two steps
    }
    cur // n = 0 and n = 1 skip the loop: the range is empty
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * 2..=n is empty when n < 2, so the base cases need no if. 0..n - 1 would panic for n = 0, because n is unsigned.
// * The type of prev and cur comes from the return type: the compiler infers u64 from the last line.
// * u64 holds the answer up to n = 92, i64 up to n = 91, u128 up to n = 185.
// * checked_add returns None on overflow. Use it when the limit on n is not certain, because a release build wraps
//   without a word.
// <<< HIDE
