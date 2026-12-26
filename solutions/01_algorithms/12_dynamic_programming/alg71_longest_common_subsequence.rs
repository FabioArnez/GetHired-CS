// alg71 · Longest Common Subsequence

pub fn lcs_length(a: &str, b: &str) -> usize {
    // >>> SOLUTION
    let b = b.as_bytes(); // the letters are ASCII, so one byte is one character
    let mut prev = vec![0; b.len() + 1]; // prev[j]: LCS length of the prefix of a so far and b[..j]
    let mut cur = prev.clone();
    for x in a.bytes() {
        for (j, &y) in b.iter().enumerate() {
            cur[j + 1] = if x == y {
                prev[j] + 1 // use both last characters
            } else {
                prev[j + 1].max(cur[j]) // leave out one of them
            };
        }
        std::mem::swap(&mut prev, &mut cur);
    }
    prev[b.len()]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(a) * len(b)) time, O(len(b)) space. Exchange a and b first if b is the longer one.
// * a.chars().nth(i) starts from the front each time and is O(i). For indexing, use the bytes (ASCII only) or collect
//   into a Vec<char> once.
// * mem::swap exchanges the two vectors without copying their elements. prev = cur would move cur away, and the next
//   round could not use it.
// * The full table is vec![vec![0; m + 1]; n + 1]: vec! clones the inner row, so the rows are independent.
// * enumerate counts from 0 and the table from 1: the row is indexed with j + 1, the string never with j - 1.
// <<< HIDE
