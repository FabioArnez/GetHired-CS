// lbs05 · Market Stalls Far Apart
//
// The positions and every distance between two of them fit in an `i32`.

pub fn widest_spacing(spots: &[i32], k: usize) -> i32 {
    let can_place = |gap: i32| {
        // 2. feasible: can k stalls stand so that every two neighbours are at least `gap` apart?
        let mut placed = 1; // the first stall goes on the first spot
        let mut last = spots[0]; // the position of the stall placed most recently
        for &s in &spots[1..] {
            // Put a stall on spot `s` if it is far enough from the last stall.
            // >>> SOLUTION
            if s - last >= gap {
                placed += 1;
                last = s;
            }
            // <<< SOLUTION
        }
        placed >= k
    };

    // 1. The candidate is the gap. Gap 1 always works, because the spots are different integers. The gap
    //    `hi` below is longer than the whole street, so it surely fails.
    let (mut lo, mut hi) = (1, spots[spots.len() - 1] - spots[0] + 1);
    // 3. A smaller gap is never harder to keep: can_place answers yes, ..., yes, no, ..., no.
    // 4. Search for the first gap that can NOT be kept, with the boundary loop.
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        // Throw away a half, using `can_place(mid)`.
        // >>> SOLUTION
        if can_place(mid) {
            lo = mid + 1; // mid works, and so does every smaller gap: the first failure is to the right
        } else {
            hi = mid; // mid fails: it could be the first failure, so keep it
        }
        // <<< SOLUTION
    }
    // 5. lo == hi is the first gap that fails. Return the largest gap that works.
    // >>> SOLUTION
    lo - 1
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log R) time with R the length of the street, O(1) space.
// * &spots[1..] is a view of the slice, not a copy. It is fine for one spot (an empty slice) and panics for none.
// * The closure only reads spots and k, so it borrows them, and the loop below can go on using both.
// * placed takes its type from the comparison with k, which is a usize. The gap is a distance between positions, so
//   it is an i32 like them.
// * `if let Some((&first, rest)) = spots.split_first()` gives the first spot and the others without an index.
// <<< HIDE
