// ldp02 · Best Score with Hops of 2 or 3

pub fn best_hop_score(cells: &[i32]) -> Option<i32> {
    // >>> SOLUTION
    let n = cells.len();
    let mut best: Vec<Option<i32>> = vec![None; n]; // best[i]: the best score of a trip that ends on cell i
    best[0] = Some(cells[0]); // it starts on cell 0
    // Left to right; cell 1 stays unreachable.
    for i in 2..n {
        let mut before = best[i - 2]; // the last hop had length 2 ...
        if i >= 3 {
            before = before.max(best[i - 3]); // ... or length 3; None loses every max
        }
        best[i] = before.map(|score| score + cells[i]);
    }
    best[n - 1]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space. Three variables would do.
// * None is smaller than every Some, so max works on Options and does what minus infinity does in Python.
// * map adds to the score if there is one and leaves None as it is. So "unreachable" spreads by itself.
// * i32::MIN as minus infinity is a trap: i32::MIN + (-1) is an overflow and panics.
// * `for i in 2..n` runs zero times when n is 1 or 2. No special case is needed for the short rows.
// * best[i - 3] with i = 2 panics, because 2 - 3 is not a usize. In Python the same slip reads the last cell.
// <<< HIDE
