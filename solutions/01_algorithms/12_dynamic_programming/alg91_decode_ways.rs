// alg91 · Decode Ways
//
// The tests stay below 2^63, so `i64` is enough for the count.

pub fn num_decodings(s: &str) -> i64 {
    // >>> SOLUTION
    let digits = s.as_bytes();
    let (mut before, mut ways) = (0, 1); // for the prefixes that end one character earlier, and here
    for (i, &d) in digits.iter().enumerate() {
        let mut now = 0;
        if d != b'0' {
            now += ways; // this digit alone
        }
        if i > 0 && matches!((digits[i - 1], d), (b'1', _) | (b'2', b'0'..=b'6')) {
            now += before; // the last two digits together: 10 to 26
        }
        (before, ways) = (ways, now);
    }
    ways
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * as_bytes gives indexable ASCII without copying. b'0' is the byte of that character.
// * matches! tests a value against a pattern: "10 to 19, or 20 to 26" reads almost like the statement.
// * The answer grows like the Fibonacci numbers: it leaves 32 bits after about 45 digits, 64 bits after about 90.
// <<< HIDE
