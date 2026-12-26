// ldp06 · Books on Shelves
#include "gym.hpp"

int lowest_bookcase(const vector<pair<int, int>>& books, int width) {
    // >>> SOLUTION
    int n = ssize(books);
    vector<int> cost(n + 1, INT_MAX);  // cost[i]: the lowest bookcase for the first i books
    cost[0] = 0;                       // no books, no shelf
    for (int i = 1; i <= n; ++i) {
        int used = 0, tallest = 0;          // the last shelf: its thickness so far and its tallest book
        for (int j = i - 1; j >= 0; --j) {  // it holds the books j .. i - 1
            auto [thickness, height] = books[j];
            used += thickness;
            if (used > width) break;  // book j does not fit any more, and neither does a longer shelf
            tallest = max(tallest, height);
            cost[i] = min(cost[i], cost[j] + tallest);
        }
    }
    return cost[n];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * b) time (b = the largest number of books on one shelf), O(n) space.
// * INT_MAX + tallest would overflow. It cannot happen here, because every cost[j] with j < i is filled already: a
//   single book always fits on a shelf. If some cells can stay unknown, test them before you add.
// * With size_t j, the loop `j >= 0; --j` never ends: a number without a sign is always at least 0. Keep j an int.
// * vector<int> cost(n + 1, INT_MAX) works for n = 0 as well: one cell, and the answer is cost[0].
// <<< HIDE
