// ldp05 · The Best-Paid Bookings

pub fn best_bookings(bookings: &[(i32, i32, i32)]) -> Vec<usize> {
    let n = bookings.len();
    if n == 0 {
        return vec![];
    }
    let mut best: Vec<i32> = vec![0; n]; // 1. the cell: the largest total of a choice whose LAST booking is i
    let mut prev: Vec<Option<usize>> = vec![None; n]; // the booking chosen directly before i (None: i is the first)
    // 4. the order: left to right
    for i in 0..n {
        let (start, _, fee) = bookings[i];
        best[i] = fee; // 3. the base case: booking i on its own
        // 2. the recurrence: look back at every earlier booking j
        for j in 0..i {
            // May booking i follow booking j, and does that beat what best[i] holds so far?
            // If so, write the better total into best[i] and remember j in prev[i].
            // >>> SOLUTION
            if bookings[j].1 <= start && best[j] + fee > best[i] {
                best[i] = best[j] + fee;
                prev[i] = Some(j);
            }
            // <<< SOLUTION
        }
    }
    let last: usize = {
        // 5. the answer: the best choice may end with any booking. Give the position of the largest cell.
        // >>> SOLUTION
        (0..n).max_by_key(|&i| best[i]).unwrap() // n is at least 1, so there is a largest cell
        // <<< SOLUTION
    };
    let mut chosen: Vec<usize> = vec![];
    // Walk back from `last` along `prev` until it says None, and append every position you pass to `chosen`.
    // >>> SOLUTION
    let mut at = Some(last);
    while let Some(i) = at {
        chosen.push(i);
        at = prev[i];
    }
    // <<< SOLUTION
    chosen.reverse(); // the walk met the bookings from the last one to the first one
    chosen
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(n) space.
// * max_by_key over the positions gives the position of the largest cell. With equal cells it returns the last one,
//   where best.index(max(best)) in Python returns the first. Both are allowed here.
// * The result is an Option, because a range can be empty. The unwrap is safe after the test for n == 0.
// * Option<usize> in prev replaces a special number such as -1, and `while let` is the walk along it.
// * Some(last) starts the walk, and the None of the first booking ends it. No separate test is needed.
// <<< HIDE
