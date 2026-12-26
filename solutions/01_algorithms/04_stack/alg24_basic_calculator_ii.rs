// alg24 · Basic Calculator II
//
// All values, also those in between, fit in 64 bits but not in 32: use `i64`. The `/` of Rust on integers already
// truncates toward zero.

pub fn calculate(s: &str) -> i64 {
    // >>> SOLUTION
    let mut terms: Vec<i64> = Vec::new(); // signed terms; the answer is their sum
    let mut num = 0; // the number being read
    let mut op = '+'; // the operator that came before num
    for c in s.chars().chain(['+']) {
        // The extra '+' completes the last number.
        if c == ' ' {
            continue;
        }
        if let Some(digit) = c.to_digit(10) {
            num = num * 10 + i64::from(digit);
            continue;
        }
        // num is complete: apply the operator in front of it.
        match op {
            '+' => terms.push(num),
            '-' => terms.push(-num),
            '*' => *terms.last_mut().unwrap() *= num, // the first operator is '+', so there is a term
            _ => *terms.last_mut().unwrap() /= num,
        }
        op = c;
        num = 0;
    }
    terms.iter().sum()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * chain accepts anything that can be iterated, here an array: the sentinel is added without copying the string.
// * last_mut returns Option<&mut i64>: the * writes through the reference into the vector.
// * to_digit(10) tests and converts in one call. c as u8 - b'0' needs the test before it.
// * Only the last term can still change, so two variables (sum of the finished terms, last term) replace the Vec:
//   O(1) space.
// * For untrusted input return Result<i64, String>: an unknown character, a division by zero and an overflow
//   (checked_mul) are then errors and not panics.
// <<< HIDE
