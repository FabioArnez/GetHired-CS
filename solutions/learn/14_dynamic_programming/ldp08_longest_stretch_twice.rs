// ldp08 · The Longest Stretch That Occurs Twice

pub fn longest_repeat(s: &str) -> i32 {
    // >>> SOLUTION
    let s = s.as_bytes(); // the letters are ASCII, so one byte is one character
    let n = s.len();
    // dp[i][j], for i < j: the length of the longest stretch that ends with the i-th letter of s and, a second
    // time, with the j-th letter. Row 0 and column 0 stand for "no letters yet" and stay 0.
    let mut dp = vec![vec![0; n + 1]; n + 1];
    let mut best = 0;
    for i in 1..=n {
        // j > i: a position is never compared with itself.
        for j in i + 1..=n {
            if s[i - 1] == s[j - 1] {
                dp[i][j] = dp[i - 1][j - 1] + 1;
                best = best.max(dp[i][j]);
            }
        }
    }
    best
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space. Two rows bring the space to O(n).
// * A &str cannot be indexed with s[i]. as_bytes gives a view that can, and it costs nothing. For text with other
//   letters, collect the chars into a Vec<char> once.
// * dp[i][j] = dp[i - 1][j - 1] + 1 compiles, because the number on the right is copied before the cell on the left
//   is borrowed for writing.
// * i + 1..=n means (i + 1)..=n: the addition comes first. For i = n the range is empty.
// * With one row: walk j downwards, with .rev(), and write 0 when the letters differ. The cell still holds the value
//   of the row above.
// <<< HIDE
