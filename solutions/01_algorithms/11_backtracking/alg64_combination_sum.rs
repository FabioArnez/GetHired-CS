// alg64 · Combination Sum

pub fn combination_sum(candidates: &[i32], target: i32) -> Vec<Vec<i32>> {
    // >>> SOLUTION
    fn backtrack(cands: &[i32], remaining: i32, path: &mut Vec<i32>, out: &mut Vec<Vec<i32>>) {
        if remaining == 0 {
            out.push(path.clone());
            return;
        }
        for (i, &c) in cands.iter().enumerate() {
            if c > remaining {
                break; // prune: every later candidate is too large as well
            }
            path.push(c);
            backtrack(&cands[i..], remaining - c, path, out); // from i, not i + 1: c may be used again
            path.pop();
        }
    }
    let mut cands = candidates.to_vec(); // a copy of our own: sorting allows the early break above
    cands.sort_unstable();
    let mut out = Vec::new();
    backtrack(&cands, target, &mut Vec::new(), &mut out);
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: proportional to the search tree, which is exponential in target / min(candidates) at worst. The depth,
// and so the extra space, is at most target / min(candidates).
// * A &[i32] cannot be sorted: the type already promises the caller that nothing changes. to_vec makes the copy.
// * sort_unstable needs no extra memory and is usually faster. Stability means nothing for plain numbers.
// * The slice carries the start position, so there is no index to pass and none to get wrong.
// * With unsigned numbers, `remaining - c` before the comparison would panic on overflow (or wrap in a release
//   build). checked_sub returns an Option and joins the test and the subtraction.
// <<< HIDE
