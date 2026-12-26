// alg50 · Merge Intervals

pub fn merge(intervals: &[[i32; 2]]) -> Vec<[i32; 2]> {
    // >>> SOLUTION
    let mut sorted = intervals.to_vec(); // a copy: the caller's slice is read-only
    sorted.sort_unstable_by_key(|iv| iv[0]);
    let mut merged: Vec<[i32; 2]> = Vec::new();
    for [start, end] in sorted {
        match merged.last_mut() {
            // Overlaps (or touches) the last one. max: [1, 10] followed by [2, 3] must stay [1, 10].
            Some(last) if start <= last[1] => last[1] = last[1].max(end),
            _ => merged.push([start, end]),
        }
    }
    merged
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time for the sort, O(n) extra space.
// * last_mut returns Option<&mut [i32; 2]>: "is there a last interval?" and "change it" in one step. In the other arm
//   that borrow is over, so push is allowed.
// * sort is stable and needs extra memory; sort_unstable works in place and is usually faster. The order of equal
//   starts does not matter here.
// * [i32; 2] is Copy: the pairs lie next to each other in one allocation, and pushing one copies 8 bytes.
// * If the caller no longer needs the intervals, take a Vec by value and sort it without a copy.
// <<< HIDE
