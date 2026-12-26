// alg21 · Evaluate Reverse Polish Notation
//
// Tokens arrive as strings. Values fit in 64 bits, so use `i64`.

pub fn eval_rpn(tokens: &[String]) -> i64 {
    // >>> SOLUTION
    let mut stack: Vec<i64> = Vec::new();
    for t in tokens {
        if let Ok(x) = t.parse() {
            stack.push(x); // parse accepts "-5" but not "-"
            continue;
        }
        let b = stack.pop().unwrap(); // the right operand is on top
        let a = stack.pop().unwrap();
        stack.push(match t.as_str() {
            "+" => a + b,
            "-" => a - b,
            "*" => a * b,
            _ => a / b, // Rust truncates towards zero, as asked
        });
    }
    stack.pop().unwrap()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * match works on &str, so turn the String into one with as_str(). The last arm `_` must cover everything else:
//   the compiler refuses a match with gaps.
// * Division truncates towards zero; div_euclid and rem_euclid are the versions whose remainder is never negative.
// * unwrap states "the expression is valid". For untrusted input return Result<i64, String> and use `?`.
// * parse() knows from the type of the stack that it has to produce an i64.
// <<< HIDE
