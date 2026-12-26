```rust part
pub fn solve(items: &[i32]) -> Vec<Vec<i32>> {
    // an inner fn, because a closure cannot call itself; it receives everything it reads or changes
    fn backtrack(items: &[i32], state: State, path: &mut Vec<i32>, out: &mut Vec<Vec<i32>>) {
        if is_complete(path) {            // a leaf (or, for subsets, every node)
            out.push(path.clone());       // CLONE: `path` keeps changing after this line
            return;
        }
        for choice in candidates(items, state) {
            if !is_valid(choice) {        // prune: skip choices that cannot lead to a solution
                continue;
            }
            path.push(choice);            // 1. choose
            backtrack(items, next_state, path, out);  // 2. explore
            path.pop();                   // 3. un-choose: restore exactly what step 1 changed
        }
    }
    let mut out = vec![];
    backtrack(items, initial_state, &mut vec![], &mut out);
    out
}
```
