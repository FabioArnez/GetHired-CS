// lbs06 · The Smallest Truck
//
// Each weight fits in an `i32`. The sum of all weights can reach 10^14, so the answer is an `i64`.

pub fn smallest_truck(weights: &[i32], days: i32) -> i64 {
    // >>> SOLUTION
    // One pass: fill each day as far as it goes. Needs capacity >= the heaviest parcel, which `lo` guarantees.
    let feasible = |capacity: i64| {
        let (mut used, mut load) = (1, 0);
        for &w in weights {
            let w = i64::from(w);
            if load + w > capacity {
                used += 1; // this parcel does not fit any more: it starts the next day
                load = 0;
            }
            load += w;
        }
        used <= days
    };

    // The candidates: the truck must carry the heaviest parcel, and carrying everything at once is enough.
    let mut lo = weights.iter().copied().max().map_or(0, i64::from);
    let mut hi = weights.iter().copied().map(i64::from).sum();
    // A larger truck never needs more days, so feasible runs no, ..., no, yes, ..., yes: find the first yes.
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if feasible(mid) {
            hi = mid; // enough: mid could be the smallest
        } else {
            lo = mid + 1; // not enough, and no smaller truck is either
        }
    }
    lo
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log S) time with S the sum of the weights, O(1) space.
// * weights.iter().sum::<i32>() adds in i32 and overflows. Convert every weight first: map(i64::from) before sum().
// * i64::from(w) compiles because every i32 fits in an i64. `as` also accepts conversions that lose digits.
// * max() returns an Option, because the slice may be empty. map_or(0, i64::from) handles that case, and unwrap would
//   also be right here because there is at least one parcel.
// * `let w = i64::from(w);` shadows the name: the rest of the loop cannot use the i32 by accident.
// <<< HIDE
