// lintv02 · Free Times in a Working Day
//
// Each booking is an array `[start, end]`, and so is each free time. Times go up to 10^12: use `i64`.

pub fn free_times(bookings: &[[i64; 2]], opens: i64, closes: i64) -> Vec<[i64; 2]> {
    // >>> SOLUTION
    let mut xs = bookings.to_vec(); // a copy: the caller's list stays as it is
    xs.sort();
    let mut free = vec![];
    let mut far = opens; // the furthest end so far: the day is accounted for up to this moment
    for [start, end] in xs {
        if start > far {
            free.push([far, start]); // a gap between everything so far and this booking
        }
        far = far.max(end); // never far = end: this booking may lie inside an earlier, longer one
    }
    if far < closes {
        free.push([far, closes]); // the time after the last booking has ended
    }
    free
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time for the sort, O(n) extra space for the sorted copy and the answer.
// * for [start, end] in xs takes each array apart: a pattern of an array always fits, so no check is needed. The same
//   pattern on a Vec<i64> does not compile, because its length is not known.
// * The loop uses xs up. After it, xs is gone; write &xs to keep it.
// * sort_unstable_by_key(|b| b[0]) sorts by the start alone and without extra memory. Equal starts may then come in
//   any order, and max makes that harmless.
// * [i64; 2] is Copy: the two numbers lie in the vector itself, side by side with their neighbours.
// <<< HIDE
