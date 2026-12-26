// lrust03 · Last Even Number
pub fn last_even(nums: &[i32]) -> Option<i32> {
    for &x in nums.iter().rev() {
        // >>> SOLUTION
        if x % 2 == 0 {
            return Some(x);
        }
        // <<< SOLUTION
    }
    None
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * The one-line form: nums.iter().rev().copied().find(|x| x % 2 == 0). `copied` turns Option<&i32> into Option<i32>.
// * -3 % 2 is -1 in Rust, so test for even with == 0. A test for odd with == 1 misses the negative numbers.
// * The type says that there may be no answer. The caller decides what that means, for example with unwrap_or(0).
// <<< HIDE
