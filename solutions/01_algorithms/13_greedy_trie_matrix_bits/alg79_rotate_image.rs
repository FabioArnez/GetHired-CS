// alg79 · Rotate an Image In Place
//
// Change the matrix you are given; nothing is returned.

pub fn rotate(matrix: &mut Vec<Vec<i32>>) {
    // >>> SOLUTION
    let n = matrix.len();
    // Step 1: transpose in place. Only the upper triangle (j > i): each pair is swapped once.
    for i in 0..n {
        for j in i + 1..n {
            let above = matrix[i][j];
            matrix[i][j] = matrix[j][i];
            matrix[j][i] = above;
        }
    }
    // Step 2: mirror each row. Transpose then mirror = 90 degrees clockwise.
    for row in matrix.iter_mut() {
        row.reverse();
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(1) extra memory.
// * std::mem::swap(&mut matrix[i][j], &mut matrix[j][i]) does not compile: it borrows matrix mutably twice, and the
//   compiler cannot see that the two rows differ. Numbers are cheap to copy, so a temporary does it.
// * For rows of something that is not Copy, split_at_mut(j) gives two separate mutable halves.
// <<< HIDE
