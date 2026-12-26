// lwin03 · Longest Stretch With At Most k Zeros

pub fn longest_few_zeros(nums: &[i32], k: usize) -> usize {
    let mut left = 0;
    let mut zeros = 0; // the window state: how many zeros are inside nums[left..=right]
    let mut best = 0;
    for right in 0..nums.len() {
        // 1. grow: take nums[right] into the window state
        // >>> SOLUTION
        if nums[right] == 0 {
            zeros += 1;
        }
        // <<< SOLUTION
        // 2. shrink: while the window holds more than k zeros, take nums[left] out and move left
        // >>> SOLUTION
        while zeros > k {
            if nums[left] == 0 {
                zeros -= 1;
            }
            left += 1;
        }
        // <<< SOLUTION
        // 3. record: the window is valid again, and it is the longest valid one that ends at right
        best = best.max(right + 1 - left);
    }
    best
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, because left only moves forward. O(1) extra space.
// * With k = 0 the window can be empty: left is right + 1. Then right - left + 1 panics on the subtraction, while
//   right + 1 - left is 0. With usize, add first and subtract afterwards.
// * nums[left..=right] includes both ends. For an empty window, left == right + 1, that slice is allowed and empty.
// * The type of zeros comes from the comparison with k: the compiler makes it a usize.
// <<< HIDE
