// lcost01 · Steps of Three Loops in a Row
//
// A Rust integer has a limit, and for n = 10^12 the answer has more than 64 bits. So here n is at most 3 * 10^9, and
// all numbers are `i64`.

pub fn count_steps(n: i64) -> i64 {
    // Step 1, name n: here n is the argument itself.
    // Part A is one loop of n rounds.
    let part_a = n;
    let part_b: i64;
    let part_c: i64;
    // Step 3, loops inside loops multiply. Part B: n outer rounds, and the inner loop always makes 3 rounds.
    // >>> SOLUTION
    part_b = 3 * n;
    // <<< SOLUTION
    // Step 3 again. In part C the inner loop depends on i: it makes 0 rounds, then 1, then 2, ... up to n - 1.
    // Add those up with a formula.
    // >>> SOLUTION
    part_c = n * (n - 1) / 2;
    // <<< SOLUTION
    // Step 2, loops in a row add.
    part_a + part_b + part_c
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) time for the formulas. The program that they describe is O(n^2).
// * The product is computed before the division, so n * (n - 1) must fit. For n = 3 * 10^9 it is just below the limit
//   of 9.2 * 10^18. With i128 the same formula works far beyond n = 10^12.
// * With `n: usize` the formula fails for n = 0: n - 1 would be negative. A debug build panics, and so does the gym.
// * `let part_b: i64;` without a value is fine: the compiler checks that it gets one before it is read.
// * (0..n).sum::<i64>() gives the same number as part C, but it may walk through all n values: O(n).
// <<< HIDE
