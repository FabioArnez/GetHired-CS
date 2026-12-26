// lpy01 · Send One Value to the Back

pub fn send_to_back(items: &[i32], value: i32) -> Vec<i32> {
    let mut kept: Vec<i32> = Vec::new(); // 1. the values that stay in front, in their original order
    let mut moved = 0; // 2. how many times `value` was passed over
    for &x in items {
        // 3. one pass; the input is only read
        // 4. if x equals `value`, count it. Otherwise add x at the end of `kept`.
        // >>> SOLUTION
        if x == value {
            moved += 1;
        } else {
            kept.push(x);
        }
        // <<< SOLUTION
    }
    // 5. return one vector: the kept values, followed by `value` repeated `moved` times.
    // >>> SOLUTION
    kept.resize(kept.len() + moved, value);
    kept
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) extra space for the new vector.
// * resize(new_len, value) fills the new places with copies of `value`. At the end of the vector it moves nothing.
// * Vec::remove(i) moves everything behind i one place to the left. One remove per occurrence makes O(n^2).
// * `&[i32]` is a shared loan, so the function cannot change the caller's values. In Python that is only a promise, and
//   here the compiler checks it.
// * The library: items.iter().partition::<Vec<i32>, _>(|&&x| x != value) returns both groups, each in its old order.
//   Then append the second one to the first.
// <<< HIDE
