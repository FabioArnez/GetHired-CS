// alg77 · Jump Game
//
// The jump lengths are never negative, so they are `usize`, like the indices.

pub fn can_jump(nums: &[usize]) -> bool {
    // >>> SOLUTION
    let mut reach = 0; // every index in 0..=reach can be reached, and nothing beyond it so far
    for (i, &jump) in nums.iter().enumerate() {
        if i > reach {
            return false; // a gap: i and everything after it is out of reach
        }
        reach = reach.max(i + jump);
    }
    true // the loop came to the last index without a gap
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * nums.len() - 1 panics for an empty slice, because usize cannot be negative. This loop does not need it.
// * i + jump could overflow if a jump were near usize::MAX. saturating_add stops at the largest value instead.
// * As one expression, try_fold stops early on None:
//   nums.iter().enumerate().try_fold(0, |reach, (i, &j)| (i <= reach).then(|| reach.max(i + j))).is_some()
//   The loop is easier to read, and an interviewer will prefer it.
// <<< HIDE
