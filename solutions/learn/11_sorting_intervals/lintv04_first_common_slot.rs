// lintv04 · The First Slot Free for Both
//
// Each slot is an array `[start, end]`, and so is the answer.

pub fn first_common_slot(free_a: &[[i32; 2]], free_b: &[[i32; 2]], d: i32) -> Option<[i32; 2]> {
    // >>> SOLUTION
    let (mut i, mut j) = (0, 0); // the current slot of each list
    while i < free_a.len() && j < free_b.len() {
        let ([a_start, a_end], [b_start, b_end]) = (free_a[i], free_b[j]);
        let begin = a_start.max(b_start); // the time both are free begins at the later start
        let finish = a_end.min(b_end); // and is over at the earlier end
        if finish - begin >= d {
            return Some([begin, begin + d]); // the difference is negative when the slots do not overlap at all
        }
        if a_end <= b_end {
            i += 1; // drop the slot that ends first: no later slot of the other list can reach it
        } else {
            j += 1;
        }
    }
    None // one list has run out: no slot is left to pair with
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(m + n) time, O(1) extra space.
// * while let (Some(a), Some(b)) = (free_a.get(i), free_b.get(j)) puts the two length checks and the two reads into
//   one line. get returns None past the end, where [i] panics.
// * finish - begin may be negative, so the times must be signed. With u32 the subtraction would panic in a debug
//   build.
// * Two iterators with peek work too, but the two positions are easier to explain.
// * If the times were f64, max and min would still exist as methods, but sorting would need total_cmp.
// <<< HIDE
