// lpy12 · Rank Every Value

pub fn ranks(nums: &[i32]) -> Vec<usize> {
    // >>> SOLUTION
    let mut distinct = nums.to_vec(); // a copy: nums keeps its order
    distinct.sort_unstable();
    distinct.dedup();
    // In a sorted vector without repeats, the position of a value is the number of smaller values. O(log n) per value
    nums.iter().map(|x| distinct.binary_search(x).unwrap() + 1).collect()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) for the sort, then n binary searches of O(log n) each: O(n log n) time, O(n) space.
// * dedup only removes equal neighbours, so sort first.
// * binary_search returns Ok(position), or Err(position where the value would go). Every x is in `distinct`, so unwrap
//   cannot fail here.
// * sort_unstable needs no extra memory and is usually faster than sort. Equal numbers cannot be told apart, so a
//   stable sort has no advantage.
// * position() instead of binary_search is right and scans: O(n) per value, O(n^2) in all.
// * BTreeSet also gives the different values in order, but it cannot tell you the position of a value.
// <<< HIDE
