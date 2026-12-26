// alg51 · Insert an Interval

pub fn insert(intervals: &[[i32; 2]], new_interval: [i32; 2]) -> Vec<[i32; 2]> {
    // >>> SOLUTION
    let [mut start, mut end] = new_interval;
    // 1) Entirely to the left: ends before the new interval starts (strict: touching merges).
    let left = intervals.iter().take_while(|iv| iv[1] < start).count();
    let mut out = intervals[..left].to_vec();
    // 2) Overlapping: starts no later than the new interval ends. Absorb it.
    let mut right = left;
    while right < intervals.len() && intervals[right][0] <= end {
        start = start.min(intervals[right][0]);
        end = end.max(intervals[right][1]);
        right += 1;
    }
    out.push([start, end]);
    // 3) Entirely to the right.
    out.extend_from_slice(&intervals[right..]);
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) for the output.
// * Slices make the three phases visible: intervals[..left], intervals[left..right], intervals[right..]. An empty
//   range such as intervals[n..] is allowed, so the ends need no special case.
// * new_interval is Copy: the function works on its own two numbers, and the caller's pair stays as it was.
// * partition_point(|iv| iv[1] < start) finds `left` in O(log n), but copying the intervals stays O(n).
// * To change a Vec in place: v.splice(left..right, [[start, end]]) replaces the overlapping part by one interval and
//   moves the tail only once.
// <<< HIDE
