// alg81 · Single Number and Counting Bits
//
// `i32` has 32 bits, and a negative number is stored in two's complement. No `HashMap` or `HashSet` in `single_number`,
// and no `count_ones` in `count_bits`.

pub fn single_number(nums: &[i32]) -> i32 {
    // >>> SOLUTION
    nums.iter().fold(0, |acc, x| acc ^ x) // x ^ x is 0, in any order: the pairs cancel, the single value stays
    // <<< SOLUTION
}

pub fn count_bits(n: usize) -> Vec<u32> {
    // >>> SOLUTION
    let mut bits = vec![0; n + 1];
    for i in 1..=n {
        bits[i] = bits[i >> 1] + (i & 1) as u32; // i >> 1 is i without its last bit
    }
    bits
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time for both. O(1) space for single_number, O(n) for the output of count_bits.
// * acc ^ x mixes an i32 and a &i32: the operators are also defined for references, so no * is needed.
// * reduce(|a, b| a ^ b) on copied() values returns an Option, None for an empty slice. fold starts from 0 instead.
// * In Rust, & binds tighter than ==, so x & 1 == 0 means what it says. In C++ it does not. But + still binds tighter
//   than &: the brackets around i & 1 are needed.
// * In production, i.count_ones() does the job, often in one machine instruction.
// <<< HIDE
