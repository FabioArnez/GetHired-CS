// alg65 · Word Search
//
// `board` holds `char`, and you get it as `&mut`: the tests check that it is as before when `exist` returns.

pub fn exist(board: &mut Vec<Vec<char>>, word: &str) -> bool {
    // >>> SOLUTION
    // Can these letters be spelled starting at (r, c)?
    fn dfs(board: &mut [Vec<char>], r: usize, c: usize, letters: &[char]) -> bool {
        let Some((&first, rest)) = letters.split_first() else {
            return true; // nothing left to spell
        };
        if board.get(r).and_then(|row| row.get(c)) != Some(&first) {
            return false; // outside the grid, another letter, or a cell of the current path
        }
        board[r][c] = '#'; // choose: this never equals a letter
        let found = dfs(board, r + 1, c, rest)
            || dfs(board, r.wrapping_sub(1), c, rest) // 0 becomes usize::MAX, which get() rejects
            || dfs(board, r, c + 1, rest)
            || dfs(board, r, c.wrapping_sub(1), rest);
        board[r][c] = first; // un-choose on every way out, success included
        found
    }
    let letters: Vec<char> = word.chars().collect();
    let (rows, cols) = (board.len(), board[0].len());
    (0..rows).any(|r| (0..cols).any(|c| dfs(board, r, c, &letters)))
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C * 3^L) time, O(L) stack.
// * r - 1 at row 0 panics in a debug build. wrapping_sub plus get() handles all four borders in one place; the other
//   way is to compute in i32 and check before converting.
// * get returns an Option, so "outside" and "wrong letter" are one comparison with Some(&first).
// * dfs may change board while the outer loop runs, because the loop goes over index ranges. Iterating over
//   board.iter() would keep it borrowed.
// * `?` or an early return between marking and restoring would leave a '#' behind: store the result first.
// <<< HIDE
