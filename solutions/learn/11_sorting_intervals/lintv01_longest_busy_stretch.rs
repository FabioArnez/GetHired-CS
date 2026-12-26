// lintv01 · The Longest Busy Stretch
//
// Each booking is an array `[start, end]`. Times go up to 10^12: use `i64`.

pub fn longest_busy_stretch(bookings: &[[i64; 2]]) -> i64 {
    if bookings.is_empty() {
        return 0;
    }
    let mut xs = bookings.to_vec(); // 1. sort by start (a copy: the caller's list stays as it is)
    xs.sort();
    let [mut first, mut far] = xs[0]; // 2. open a group: where it starts, and its furthest end so far
    let mut best: i64 = 0;
    for &[start, end] in &xs[1..] {
        // 3. gap or no gap? A gap finishes the group: let its length compete for `best`, then open a new
        //    group with this booking. Without a gap, extend the group.
        // >>> SOLUTION
        if start > far {
            best = best.max(far - first);
            (first, far) = (start, end);
        } else {
            far = far.max(end);
        }
        // <<< SOLUTION
    }
    // 4. close the last group: return the best length, this group included.
    // >>> SOLUTION
    best.max(far - first)
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time (the sort), O(n) extra space for the sorted copy.
// * Arrays compare item by item, so sort() orders by start and then by end. sort_unstable() gives the same result
//   here and needs no extra memory; sort_by_key(|b| b[0]) looks at the start only.
// * &[start, end] in the for loop takes the two numbers out of a borrowed array. Without the &, start and end would
//   be references, and far.max(end) would not compile.
// * &xs[1..] panics on an empty vector, because 1 is past its end. The first lines have ruled that out.
// * to_vec copies an array of numbers in one piece. A Vec<Vec<i64>> would need one allocation per booking.
// <<< HIDE
