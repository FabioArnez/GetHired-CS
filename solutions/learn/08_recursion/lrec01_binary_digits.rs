// lrec01 · The Binary Digits of a Number
//
// `n` can be as large as 10^18, so it is a `u64`. Do not use `format!` with `{:b}` to convert.

pub fn to_binary(n: u64) -> String {
    // 1. base case: 0 and 1 are their own binary digits.
    // >>> SOLUTION
    if n < 2 {
        return n.to_string();
    }
    // <<< SOLUTION
    let rest = to_binary(n / 2); // 2. smaller call: the digits of n without its last binary digit
    // 3. one step: put the last binary digit of n where it belongs.
    // >>> SOLUTION
    rest + &(n % 2).to_string()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: one call for each binary digit, about log2(n) of them, and the same depth: 60 frames for 10^18.
// * `String + &str` takes the String on its left and appends to it, so `rest` is not copied. Two borrowed texts
//   cannot be added.
// * To append one character without a small String: `let mut rest = ..; rest.push(if n % 2 == 1 { '1' } else { '0'
//   });`. char::from_digit(d, 2) gives an Option, because a digit may be out of range.
// * With u64 the compiler guarantees n >= 0. An i64 would need a rule for negative numbers: -3 % 2 is -1 in Rust.
// * The library: format!("{n:b}").
// <<< HIDE
