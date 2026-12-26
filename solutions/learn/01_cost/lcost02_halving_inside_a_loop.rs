// lcost02 · Steps of a Halving Loop Inside a Loop
//
// The answer for n = 10^12 has 14 digits, so the numbers are `u64`.

pub fn count_steps(n: u64) -> u64 {
    // >>> SOLUTION
    // Halving is log n: count the rounds of the while loop once. It starts from n for every i,
    // so the count is the same in each of the n outer rounds.
    let mut halvings = 0;
    let mut size = n;
    while size > 1 {
        size /= 2;
        halvings += 1;
    }
    // Loops inside loops multiply (n * halvings); loops in a row add (+ n).
    n * halvings + n
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, about 40 rounds for n = 10^12. The program that it describes is O(n log n).
// * halvings has no type in the code. The compiler sees n * halvings and makes it a u64: both sides of an
//   arithmetic operation must have the same type.
// * n is a Copy type, so `let mut size = n;` makes a second number and n keeps its value.
// * The library: n.ilog2() is the number of halvings, exact for whole numbers. It panics for 0, and
//   n.checked_ilog2() returns None instead.
// * (n as f64).log2() as u64 is right for these n, but not for every u64: log2 of 2^49 - 1 is rounded up to 49.
// <<< HIDE
