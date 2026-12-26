// lpy04 · Which Version Is Newer?

pub fn compare_versions(a: &str, b: &str) -> i32 {
    // >>> SOLUTION
    // numbers, not text: as text, "10" < "9". parse also accepts leading zeros
    let numbers = |version: &str| -> Vec<u32> { version.split('.').map(|piece| piece.parse().unwrap()).collect() };
    let (mut xs, mut ys) = (numbers(a), numbers(b));
    let longest = xs.len().max(ys.len());
    xs.resize(longest, 0); // a missing number counts as 0
    ys.resize(longest, 0);
    xs.cmp(&ys) as i32 // element by element from the left; Less is -1, Equal is 0, Greater is 1
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time and space: one parse per piece, then one comparison.
// * split returns an iterator over &str. The pieces are views into the text, so nothing is copied before parse.
// * parse needs to know the target type. Here it comes from the return type Vec<u32>; otherwise write parse::<u32>().
// * cmp returns an Ordering. Its three values have the numbers -1, 0 and 1, so `as i32` is allowed. A match on Less,
//   Equal and Greater says the same more clearly.
// * Vectors, slices, tuples and strings all compare from the left, as in Python. vec![1, 2] < vec![1, 2, 0] holds too,
//   so both must have the same length first.
// <<< HIDE
