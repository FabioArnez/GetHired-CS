// alg80 · Spiral Matrix

pub fn spiral_order(matrix: &[Vec<i32>]) -> Vec<i32> {
    // >>> SOLUTION
    let mut out = Vec::new();
    // The rectangle that is still to visit: rows top..bottom, columns left..right (the ends are not included).
    let (mut top, mut bottom) = (0, matrix.len());
    let (mut left, mut right) = (0, matrix.first().map_or(0, Vec::len));
    while top < bottom && left < right {
        out.extend(&matrix[top][left..right]); // top row, to the right
        top += 1;
        right -= 1;
        out.extend(matrix[top..bottom].iter().map(|row| row[right])); // right column, downwards
        if top < bottom {
            bottom -= 1; // a row is left: walk it back
            out.extend(matrix[bottom][left..right].iter().rev());
        }
        if left < right {
            out.extend(matrix[top..bottom].iter().rev().map(|row| row[left])); // a column is left: walk it up
            left += 1;
        }
    }
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(m * n) time, O(1) extra space besides the output.
// * Half-open ranges suit usize: right goes down to 0 and never below. With inclusive borders, right -= 1 panics at
//   column 0, and you would have to compute in i32 and convert for every index.
// * extend takes any iterator, also one over &i32: a Vec of Copy values accepts both.
// * matrix.first() returns an Option, so an empty matrix needs no special case.
// * A slice of a row is contiguous memory, but a column is not: it needs one step per row.
// <<< HIDE
