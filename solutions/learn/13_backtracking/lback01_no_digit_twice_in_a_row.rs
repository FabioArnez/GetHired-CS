// lback01 · Codes With No Digit Twice in a Row

pub fn codes(n: usize, m: i32) -> Vec<Vec<i32>> {
    let mut result: Vec<Vec<i32>> = vec![];
    let mut path: Vec<i32> = vec![]; // ONE list for the whole search
    extend(n, m, &mut path, &mut result);
    result
}

/// Tries every digit at the next position. A closure cannot call itself, so this is a function of its own.
fn extend(n: usize, m: i32, path: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
    if path.len() == n {
        // Record: the path is complete.
        // >>> SOLUTION
        result.push(path.clone()); // a copy: the search goes on changing `path`
        // <<< SOLUTION
        return;
    }
    // which digit goes at position path.len()?
    for d in 1..=m {
        // The rule: leave out `d` when the digit before it is the same.
        // >>> SOLUTION
        if path.last() == Some(&d) {
            continue;
        }
        // <<< SOLUTION
        // Choose, explore, undo.
        // >>> SOLUTION
        path.push(d); // choose
        extend(n, m, path, result); // explore
        path.pop(); // undo
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: m * (m - 1)^(n - 1) codes for n >= 1, each copied in n steps. O(n) space besides the output.
// * The trap of the lesson cannot happen: result.push(path) does not compile, because `path` is only borrowed here.
//   The compiler makes you write the clone.
// * last() gives an Option, so one comparison covers the empty path as well: None is not equal to Some(&d).
// * `path` and `result` are &mut already. Hand them on by name. `&mut path` would be a reference to a reference.
// * pop returns the removed value as an Option, and it is ignored here.
// <<< HIDE
