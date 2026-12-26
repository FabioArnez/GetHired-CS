// alg74 · Edit Distance
//
// Two strings only (the Python version also takes lists of words).

pub fn edit_distance(a: &str, b: &str) -> usize {
    // >>> SOLUTION
    let b: Vec<char> = b.chars().collect();
    let mut row: Vec<usize> = (0..=b.len()).collect(); // row[j]: distance between the current prefix of a and b[:j]
    for (i, x) in a.chars().enumerate() {
        let mut diagonal = row[0]; // the value up and to the left, before it is overwritten
        row[0] = i + 1;
        for (j, &y) in b.iter().enumerate() {
            let above = row[j + 1];
            row[j + 1] = if x == y { diagonal } else { 1 + diagonal.min(above).min(row[j]) };
            diagonal = above;
        }
    }
    row[b.len()]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(a) * len(b)) time, O(len(b)) space.
// * b is collected into a Vec<char> because it is indexed again and again; a is only read from front to back.
// * To accept words as well: fn edit_distance<T: PartialEq>(a: &[T], b: &[T]) works for slices of anything comparable.
// * std::cmp::min takes exactly two values; chain .min(), or use [x, y, z].into_iter().min().
// <<< HIDE
