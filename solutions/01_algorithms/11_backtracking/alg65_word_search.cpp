// alg65 · Word Search
//
// `board` holds `char`, and you get it by reference: the tests check that it is as before when `exist` returns.
// gym: changes its arguments
#include "gym.hpp"

bool exist(vector<vector<char>>& board, const string& word) {
    // >>> SOLUTION
    int rows = board.size(), cols = board[0].size();
    // Can word[k..] be spelled starting at (r, c)?
    function<bool(int, int, size_t)> dfs = [&](int r, int c, size_t k) {
        if (r < 0 || r >= rows || c < 0 || c >= cols || board[r][c] != word[k]) return false;
        if (k + 1 == word.size()) return true;
        board[r][c] = '#';  // choose: this never equals a letter, so the path cannot use the cell again
        bool found = dfs(r + 1, c, k + 1) || dfs(r - 1, c, k + 1) || dfs(r, c + 1, k + 1) || dfs(r, c - 1, k + 1);
        board[r][c] = word[k];  // un-choose on every way out, success included
        return found;
    };
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c)
            if (dfs(r, c, 0)) return true;
    return false;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(R * C * 3^L) time, O(L) stack.
// * The bounds test must come first: || stops at the first true, so board[r][c] is never read outside the grid.
//   Outside, operator[] is undefined behaviour, not an exception.
// * Keep r and c signed. With size_t, r - 1 at row 0 becomes a huge number, and r < 0 is never true.
// * An exception between marking and restoring would leave the board changed. A small guard object that restores the
//   cell in its destructor is the C++ answer to that (RAII).
// * A function that must not change its input takes a const board and keeps vector<vector<bool>> seen instead.
// <<< HIDE
