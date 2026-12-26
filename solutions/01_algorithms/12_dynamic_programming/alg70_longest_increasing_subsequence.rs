// alg70 · Longest Increasing Subsequence
//
// Values need 64 bits, so they are `i64`. The slice methods `partition_point` and `binary_search` are allowed: they
// take the place of `bisect`.

pub fn lis_length_dp(nums: &[i64]) -> usize {
    // >>> SOLUTION
    let mut length = vec![1; nums.len()]; // length[i]: the longest increasing subsequence that ends at index i
    for i in 0..nums.len() {
        for j in 0..i {
            if nums[j] < nums[i] {
                length[i] = length[i].max(length[j] + 1); // nums[i] can follow nums[j]
            }
        }
    }
    length.into_iter().max().unwrap_or(0) // the best one can end anywhere; 0 for an empty list
    // <<< SOLUTION
}

pub fn lis_length_fast(nums: &[i64]) -> usize {
    // >>> SOLUTION
    let mut tails: Vec<i64> = Vec::new(); // tails[k]: smallest last value of a subsequence of length k + 1; sorted
    for &x in nums {
        let pos = tails.partition_point(|&t| t < x); // the first tail >= x
        if pos == tails.len() {
            tails.push(x); // x extends the longest one so far
        } else {
            tails[pos] = x; // same length, but a smaller last value
        }
    }
    tails.len()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time for the table, O(n log n) for the fast version, O(n) space for both.
// * partition_point with t < x is bisect_left, with t <= x it is bisect_right (then equal values may follow each
//   other).
// * binary_search returns Ok(position) when x is there and Err(where to insert it) when not. Because tails has no equal
//   values, unwrap_or_else(|p| p) gives the same position.
// * A get_mut version: match tails.get_mut(pos) { Some(t) => *t = x, None => tails.push(x) }. It compiles because the
//   borrow does not live on in the None branch.
// * max of an empty iterator is None, so the compiler reminds you of the empty list.
// * For f64 values there is no Ord, because of NaN: max_by(f64::total_cmp) is the way out.
// <<< HIDE
