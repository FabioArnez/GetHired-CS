// lintv03 · At Least Two on Duty
//
// Each shift is an array `[start, end]`. Times go up to 10^12: use `i64`. An event is a tuple of a time and a change.

pub fn time_with_two(shifts: &[[i64; 2]]) -> i64 {
    let mut events: Vec<(i64, i32)> = vec![];
    for &[start, end] in shifts {
        // 1. two events per shift: (time, change of the count)
        // >>> SOLUTION
        events.push((start, 1));
        events.push((end, -1));
        // <<< SOLUTION
    }
    events.sort(); // 2. sort the events by time
    let mut on_duty: i32 = 0; // 3. the running count
    let mut total: i64 = 0;
    let mut prev: i64 = 0; // the time of the event before the current one
    for (time, change) in events {
        // 4. `on_duty` guards have been on duty since the event before this one. If that is at least two,
        //    the time since then counts.
        // >>> SOLUTION
        if on_duty >= 2 {
            total += time - prev;
        }
        // <<< SOLUTION
        // 5. now apply this event, and remember its time for the next one.
        // >>> SOLUTION
        on_duty += change;
        prev = time;
        // <<< SOLUTION
    }
    total
}

// >>> HIDE
// Notes
// -----
// Complexity: 2n events, O(n log n) for the sort, O(n) for the walk, O(n) extra space.
// * Tuples are compared from left to right. So at equal times the -1 comes before the +1 without a comparator. Here
//   the order does not matter, in other questions it does.
// * The count is an i32 and not a usize, because a change can be -1. usize + i32 does not compile.
// * All events can be built in one line: shifts.iter().flat_map(|&[s, e]| [(s, 1), (e, -1)]).collect::<Vec<_>>().
// * The other form: a BTreeMap from time to change, with *map.entry(start).or_insert(0) += 1. It is walked in order
//   of time.
// <<< HIDE
