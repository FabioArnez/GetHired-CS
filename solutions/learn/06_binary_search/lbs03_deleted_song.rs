// lbs03 · The Deleted Song

pub fn deleted_position(before: &[i32], after: &[i32]) -> usize {
    // 1. Name what you are looking for: the position in `before` of the deleted song. Give `lo` and `hi` their
    //    starting values, so that the answer is one of the positions from lo to hi, both included.
    // >>> SOLUTION
    let (mut lo, mut hi) = (0, after.len());
    // === STUB
    // // TODO: your code here
    // let (mut lo, mut hi): (usize, usize) = todo!();
    // <<< SOLUTION
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        // 2. The question at mid: look at before[mid] and after[mid], and at nothing else.
        // 3. Keep the half that must contain the deletion. Whichever branch runs, the range must get smaller.
        // >>> SOLUTION
        if before[mid] == after[mid] {
            lo = mid + 1; // the lists are still in step here: the deletion is to the right of mid
        } else {
            hi = mid; // out of step already: the deletion is at mid or to its left
        }
        // <<< SOLUTION
    }
    lo // 4. lo == hi: the first position where the lists disagree, or the last position of `before`
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, O(1) space.
// * lo, hi and mid are usize, because they index slices. This loop never computes mid - 1, so nothing can go below 0.
// * mid < hi <= after.len(), so both reads are in bounds. A read outside a slice would panic.
// * partition_point does not fit directly: its closure receives one element of one slice, and this question needs the
//   same position in two slices.
// * The O(n) version is before.iter().zip(after).position(|(b, a)| b != a).unwrap_or(after.len()).
// <<< HIDE
