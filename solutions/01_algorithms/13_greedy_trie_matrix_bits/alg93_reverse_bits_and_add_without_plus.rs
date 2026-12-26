// alg93 · Reverse Bits and Add Without Plus
//
// `reverse_bits` works on `u32`. In `add`, do the bit work on `u32` (`a as u32` keeps the bits) and convert at the end.
// Neither `+`, `-`, `+=`, `-=` nor a method such as `wrapping_add` may appear in `add`.

pub fn reverse_bits(mut n: u32) -> u32 {
    // >>> SOLUTION
    let mut result = 0;
    for _ in 0..32 {
        result = (result << 1) | (n & 1); // exactly 32 times: leading zeros of n become trailing zeros
        n >>= 1;
    }
    result
    // <<< SOLUTION
}

pub fn add(a: i32, b: i32) -> i32 {
    // >>> SOLUTION
    let (mut x, mut y) = (a as u32, b as u32); // two's complement patterns
    while y != 0 {
        let carry = (x & y) << 1; // y holds the carries that still have to be added
        x ^= y; // the sum of every position, ignoring carries
        y = carry;
    }
    x as i32
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(32) for both, O(1) space.
// * `as` between integers of the same size keeps the bits and changes the reading. `as` to a smaller type cuts bits
//   off without a word; try_from reports it.
// * << drops the bits that fall off, but shifting by 32 or more panics in a debug build.
// * u32 has reverse_bits, count_ones, leading_zeros and trailing_zeros built in: name them, then write the loop.
// <<< HIDE
