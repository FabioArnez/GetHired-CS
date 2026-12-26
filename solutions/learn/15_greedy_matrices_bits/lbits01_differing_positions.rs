// lbits01 · In How Many Positions Do Two Rows Differ?
//
// `a` and `b` are `u64` here: whole numbers from 0 to 2^64 - 1, 64 switches each.

pub fn differing_positions(a: u64, b: u64) -> u32 {
    let mut diff: u64;
    // 1. mark the positions that differ: a switch of `diff` is on exactly where a and b disagree
    // >>> SOLUTION
    diff = a ^ b;
    // <<< SOLUTION
    let mut count = 0;
    while diff != 0 { // 2. one round for each switch of `diff` that is on
        // 3. switch off the lowest switch of `diff` that is on
        // >>> SOLUTION
        diff = diff & (diff - 1);
        // <<< SOLUTION
        count += 1;
    }
    count
}

// >>> HIDE
// Notes
// -----
// Complexity: one round per differing position, at most 64. O(1) space.
// * In one line: (a ^ b).count_ones(). It returns a u32, and exists for signed types too. Say that you know it, then
//   write the loop.
// * diff - 1 is safe only because the loop runs while diff is not 0. On a u64 of 0 it would panic in a debug build.
// * For i32 parameters, (a ^ b) as u32 keeps the 32 bits and makes the rest of the loop unsigned.
// * diff &= diff - 1 is the usual short form of the line in the loop.
// <<< HIDE
