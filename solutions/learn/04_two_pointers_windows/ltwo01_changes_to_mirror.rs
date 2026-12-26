// ltwo01 · Changes Needed to Read the Same Both Ways
//
// The code that is given returns early for an empty list: `nums.len() - 1` would go below 0, and a `usize` cannot.

pub fn changes_needed(nums: &[i32]) -> i32 {
    if nums.is_empty() {
        return 0;
    }
    let (mut lo, mut hi) = (0, nums.len() - 1); // one pointer at each end
    let mut changes = 0;
    while lo < hi {
        // a pair needs two different positions
        // 1. look at the two ends: if the two values differ, count one replacement.
        // >>> SOLUTION
        if nums[lo] != nums[hi] {
            changes += 1;
        }
        // <<< SOLUTION
        // 2. move what is finished. Each position has one partner only, its mirror image.
        // >>> SOLUTION
        lo += 1;
        hi -= 1;
        // <<< SOLUTION
    }
    changes
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (n / 2 rounds), O(1) extra space.
// * hi -= 1 is safe: inside the loop hi is larger than lo, so it is at least 1.
// * With a half-open range there is no special case: start with hi = nums.len() and compare nums[lo] with nums[hi - 1]
//   while lo + 1 < hi.
// * Iterators say it in one line, without a copy: nums.iter().zip(nums.iter().rev()).take(nums.len() / 2) gives the
//   mirror pairs, and .filter(|(a, b)| a != b).count() counts the different ones.
// <<< HIDE
