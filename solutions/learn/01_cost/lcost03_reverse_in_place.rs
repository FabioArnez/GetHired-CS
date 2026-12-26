// lcost03 · Reverse a List In Place
//
// The function returns nothing: `&mut [i32]` lends you the caller's own elements, so your changes stay.
// `nums.reverse()` from the library would do the whole exercise. Write the steps yourself.

pub fn reverse_in_place(nums: &mut [i32]) {
    let mut i = 0; // 1. one index at each end of the slice
    let mut j = nums.len().saturating_sub(1); // stays at 0 for an empty slice: a usize cannot be -1
    while i < j {
        // 2. until the two indices meet
        // 3. swap the items at i and j. No new vector: two items change places.
        // >>> SOLUTION
        nums.swap(i, j);
        // <<< SOLUTION
        // 4. move both indices one place towards the middle.
        // >>> SOLUTION
        i += 1;
        j -= 1;
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (n / 2 swaps), O(1) extra space.
// * nums.swap(i, j) is a method of the slice. std::mem::swap(&mut nums[i], &mut nums[j]) does not compile: it would
//   need two exclusive loans of nums at the same time.
// * (nums[i], nums[j]) = (nums[j], nums[i]) also works for i32, because both values are copied before the writes.
// * j -= 1 cannot go below 0: inside the loop j is larger than i, so it is at least 1.
// * &mut [i32] is enough here. &mut Vec<i32> is only needed by a function that changes the length.
// <<< HIDE
