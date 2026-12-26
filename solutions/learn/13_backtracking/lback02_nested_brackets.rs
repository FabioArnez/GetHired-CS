// lback02 · Every Way to Nest Brackets

pub fn nestings(n: usize) -> Vec<String> {
    // >>> SOLUTION
    let mut result = vec![];
    extend(n, 0, 0, &mut String::new(), &mut result);
    result
    // <<< SOLUTION
}

// >>> HIDE
/// `opened` and `closed`: how many "(" and how many ")" the path holds.
fn extend(n: usize, opened: usize, closed: usize, path: &mut String, result: &mut Vec<String>) {
    if path.len() == 2 * n {
        result.push(path.clone());
        return;
    }
    // A "(" is allowed while one is left.
    if opened < n {
        path.push('(');
        extend(n, opened + 1, closed, path, result);
        path.pop();
    }
    // A ")" is allowed while a bracket is open.
    if closed < opened {
        path.push(')');
        extend(n, opened, closed + 1, path, result);
        path.pop();
    }
}

// Notes
// -----
// Complexity: the number of results (the Catalan numbers, 4862 for n = 9) times 2n.
// * A String can be the path: push adds a char at the end and pop removes it. No list of characters and no join.
// * len counts bytes. That is the number of characters here, because a bracket takes one byte.
// * `&mut String::new()` lends a value without a name. It lives until the end of the statement, long enough for the
//   whole search.
// * The two counts are passed by value. Each call has its own, so there is nothing to undo for them.
// <<< HIDE
