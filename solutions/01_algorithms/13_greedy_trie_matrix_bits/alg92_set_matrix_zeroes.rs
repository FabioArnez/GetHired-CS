// alg92 · Set Matrix Zeroes
//
// Change the matrix you are given; nothing is returned.

pub fn set_zeroes(matrix: &mut Vec<Vec<i32>>) {
    // >>> SOLUTION
    let (rows, cols) = (matrix.len(), matrix[0].len());
    // matrix[0][0] can hold only one mark. It marks row 0; this flag stands for column 0.
    let clear_col0 = matrix.iter().any(|row| row[0] == 0);
    // Read: matrix[r][0] marks row r, matrix[0][c] marks column c.
    for r in 0..rows {
        for c in 1..cols {
            if matrix[r][c] == 0 {
                matrix[r][0] = 0;
                matrix[0][c] = 0;
            }
        }
    }
    // Write: the inner cells first, while row 0 and column 0 still hold the marks.
    for r in 1..rows {
        for c in 1..cols {
            if matrix[r][0] == 0 || matrix[0][c] == 0 {
                matrix[r][c] = 0;
            }
        }
    }
    if matrix[0][0] == 0 {
        matrix[0].fill(0); // before column 0, which overwrites the corner
    }
    if clear_col0 {
        for row in matrix.iter_mut() {
            row[0] = 0;
        }
    }
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C) time, O(1) extra space.
// * With iter_mut over the rows you cannot also touch matrix[0]: the whole matrix is borrowed. Indexing borrows only
//   for the length of one expression, so it compiles.
// * split_first_mut gives row 0 and the other rows as two separate mutable borrows. Then the inner loops can run over
//   zipped iterators, without an index check per cell.
// * The simple version with O(R + C) memory uses two Vec<bool>: collect the marks first, then clear.
// * slice::fill sets a whole row in one call.
// <<< HIDE
