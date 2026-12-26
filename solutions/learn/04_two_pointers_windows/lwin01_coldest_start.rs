// lwin01 · Where the Coldest Stretch Starts
//
// The totals are `i64` and the values are `i32`: `i64::from(x)` turns one into the other.

pub fn coldest_start(temps: &[i32], k: usize) -> usize {
    let mut total: i64 = temps[..k].iter().map(|&t| i64::from(t)).sum(); // 1. build the first window: days 0 to k - 1
    let mut best_total = total; // 3. record: the first window is the best so far, and it starts at day 0
    let mut best_start = 0;
    for i in k..temps.len() {
        // 2. slide: day i enters
        // add the entering item and take off the leaving item
        // >>> SOLUTION
        total += i64::from(temps[i]) - i64::from(temps[i - k]);
        // <<< SOLUTION
        // 3. record: if this window is colder than the best so far, remember its total and where it starts
        // >>> SOLUTION
        if total < best_total {
            best_total = total;
            best_start = i + 1 - k;
        }
        // <<< SOLUTION
    }
    best_start
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space. Adding every stretch up again is O(n * k).
// * i + 1 - k and i - k + 1 are the same number here, because i is never smaller than k. In a loop that starts at 0
//   only the first form is safe with a usize, and only from i = k - 1 on: i - k would go below 0.
// * temps[..k] panics when k is larger than the slice. A Python slice would be shorter without a word.
// * temps.windows(k) gives every stretch as a slice. Calling sum on each of them is the O(n * k) version, however short
//   the line looks.
// <<< HIDE
