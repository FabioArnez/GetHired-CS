// lcost04 · Rotate Right by One, In Place
//
// The function returns nothing: `&mut [i32]` lends you the caller's own elements, so your changes stay.
// Where the problem says slice, think of `to_vec` or `clone`: one test reads your code and refuses a second vector, and
// it also refuses `rotate_right` from the library.

pub fn rotate_right_one(nums: &mut [i32]) {
    // >>> SOLUTION
    // The last value would be lost: keep it in a variable (O(1) extra space). An empty slice has none.
    let Some(&last) = nums.last() else { return };
    for i in (1..nums.len()).rev() {
        nums[i] = nums[i - 1]; // from the right, so every item is copied before it is overwritten
    }
    nums[0] = last;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * The pattern Some(&last) copies the number out of the slice. With Some(last) it would stay a loan of nums, and the
//   writes in the loop would not compile (E0506).
// * (1..n).rev() counts down without an index that could fall below 0, and it is empty for n = 0 and n = 1.
// * A slice in Rust (&nums[1..]) is a view and copies nothing. A second vector comes from to_vec, clone or collect.
// * The library: nums.rotate_right(1) works in place, for any number of places, in O(n).
//   nums.copy_within(..n - 1, 1) does the shift alone.
// <<< HIDE
