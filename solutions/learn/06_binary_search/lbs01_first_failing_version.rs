// lbs01 · First Failing Version
//
// `passes` is a closure: call it like a function, `passes(3)`.

pub fn first_failing(n: i32, passes: impl Fn(i32) -> bool) -> Option<i32> {
    // 1. The test: "version v fails". Along the versions its answers run no, ..., no, yes, ..., yes.
    // 2. Set the range: give `lo` and `hi` their starting values. The answer is one of the numbers from lo to
    //    hi, both included, and the largest of them must stand for "no version fails".
    // >>> SOLUTION
    let (mut lo, mut hi) = (1, n + 1);
    // === STUB
    // // TODO: your code here
    // let (mut lo, mut hi): (i32, i32) = todo!();
    // <<< SOLUTION
    while lo < hi {
        let mid = lo + (hi - lo) / 2; // 3. look at the middle: lo <= mid < hi
        // 4. Throw away a half, using `passes(mid)`. Whichever branch runs, the range must get smaller.
        // >>> SOLUTION
        if passes(mid) {
            lo = mid + 1; // mid passes, and so does everything before it: the first failure is to the right
        } else {
            hi = mid; // mid fails: it could be the first failure, so keep it
        }
        // <<< SOLUTION
    }
    // 5. lo == hi: the boundary. Return it, or None if it is the number that stands for "no version fails".
    // >>> SOLUTION
    if lo <= n { Some(lo) } else { None }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) calls of passes, O(1) space.
// * `(lo <= n).then_some(lo)` is the short form of the last line.
// * lo + hi can overflow an i32 when n is close to 2^31 - 1: a panic in a debug build, a negative number in a release
//   build. lo + (hi - lo) / 2 cannot. n + 1 has the same limit: say it, or use i64.
// * `impl Fn(i32) -> bool` is compiled once for every closure type, so the call can be inlined.
//   `&dyn Fn(i32) -> bool` is one function for all of them, with an indirect call.
// * partition_point is a method of slices. A range such as 1..=n has no such method, so this loop is written by hand.
// <<< HIDE
