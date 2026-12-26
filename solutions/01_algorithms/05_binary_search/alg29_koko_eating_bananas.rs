// alg29 · Koko Eating Bananas
//
// Piles, `h` and the answer fit in an `i32`.

pub fn min_eating_speed(piles: &[i32], h: i32) -> i32 {
    // >>> SOLUTION
    // Up to 10^4 piles of 10^9 hours each: the sum needs an i64. (p + k - 1) / k is p / k rounded up.
    let hours = |k: i32| -> i64 { piles.iter().map(|&p| i64::from((p + k - 1) / k)).sum() };

    let (mut lo, mut hi) = (1, *piles.iter().max().unwrap()); // at speed hi, every pile takes one hour
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        if hours(mid) <= i64::from(h) {
            hi = mid; // fast enough; maybe a slower speed is too
        } else {
            lo = mid + 1; // too slow, and so is every speed below mid
        }
    }
    lo
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log M) time with M the largest pile, O(1) space.
// * sum() adds in the type it returns, so each term is converted before the sum. Summing i32 values and converting the
//   result afterwards overflows: a panic in a debug build, a wrong number in a release build.
// * i64::from(x) compiles only for conversions that lose nothing. `as` also cuts values off, silently.
// * p + k - 1 stays below 2 * 10^9 and fits in an i32. On unsigned integers, p.div_ceil(k) rounds up and cannot
//   overflow.
// * max() returns an Option because the slice may be empty. The constraints exclude that, so unwrap is fine.
// * partition_point works on slices, not on a range of numbers: a search over answers needs its own loop.
// <<< HIDE
