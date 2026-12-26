// lpy11 · Players Ahead on the Leaderboard

pub fn players_ahead(scores: &[i32], new: i32) -> usize {
    let mut lo: usize;
    let mut hi: usize;
    // 1. Set the range: give `lo` and `hi` their starting values. The answer is somewhere from lo to hi,
    //    both included.
    // >>> SOLUTION
    lo = 0;
    hi = scores.len();
    // <<< SOLUTION
    while lo < hi {
        // 2. loop while more than one answer is possible
        let mid = lo + (hi - lo) / 2; // 3. look at the middle
        // 4. Throw away a half. Whichever branch runs, the range must get smaller.
        // >>> SOLUTION
        if scores[mid] > new {
            lo = mid + 1; // mid is ahead, and so is everything to its left: the answer is to the right
        } else {
            hi = mid; // mid is not ahead: it could be the answer, so keep it
        }
        // <<< SOLUTION
    }
    lo // 5. lo == hi: the number of scores ahead of `new`
}

// >>> HIDE
// Notes
// -----
// Complexity: the range halves every round: O(log n) time, O(1) space.
// * The library: scores.partition_point(|&s| s > new) is the whole function. It returns the first index for which the
//   answer is false, and the values must be sorted so that all the "true" ones stand in front.
// * scores.binary_search(&new) expects an ascending slice. binary_search_by(|s| new.cmp(s)) searches a descending one.
//   With equal values it may return any of their positions, so it does not answer this question.
// * hi never becomes negative here, because the loop only sets it to mid. The version with hi = mid - 1 panics for
//   mid = 0, since a usize has no -1.
// * `new` is not a keyword in Rust. It is only the usual name of a constructor.
// <<< HIDE
