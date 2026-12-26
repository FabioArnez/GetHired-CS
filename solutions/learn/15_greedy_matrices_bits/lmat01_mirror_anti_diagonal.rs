// lmat01 · Mirror Along the Anti-Diagonal, In Place
//
// Change the matrix you are given; nothing is returned.

pub fn mirror_anti_diagonal(m: &mut Vec<Vec<i32>>) {
    let n = m.len();
    for r in 0..n {
        let width: usize;
        // 1. the half: set `width` to the number of cells of row r above the anti-diagonal (r + c < n - 1)
        // >>> SOLUTION
        width = n - 1 - r;
        // <<< SOLUTION
        for c in 0..width {
            let (pr, pc): (usize, usize);
            // 2. the partner of (r, c): the row `pr` and the column `pc` that the mirror sends it to
            // >>> SOLUTION
            (pr, pc) = (n - 1 - c, n - 1 - r);
            // <<< SOLUTION
            // 3. swap the two cells (given)
            let value = m[r][c];
            m[r][c] = m[pr][pc];
            m[pr][pc] = value;
        }
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(1) extra memory, one swap per pair.
// * std::mem::swap(&mut m[r][c], &mut m[pr][pc]) does not compile: it borrows m mutably twice. Numbers are cheap to
//   copy, so one temporary value does it.
// * n - 1 - r cannot go below 0, because r < n inside the loop. An expression such as r + c < n - 1 before the loop
//   would panic for an empty matrix: write r + c + 1 < n.
// * &mut [Vec<i32>] would be enough as a parameter, since no row is added or removed.
// * If the values were not Copy, m.split_at_mut(pr) would give two halves that can be changed at the same time.
// <<< HIDE
