// lgraph06 · Fewest Moves of a Knight
#include "gym.hpp"

int knight_moves(int n, pair<int, int> start, pair<int, int> goal) {
    // >>> SOLUTION
    static constexpr pair<int, int> jumps[] = {{-2, -1}, {-2, 1}, {-1, -2}, {-1, 2}, {1, -2}, {1, 2}, {2, -1}, {2, 1}};
    vector<vector<int>> dist(n, vector<int>(n, -1));  // -1: not met yet
    dist[start.first][start.second] = 0;
    queue<pair<int, int>> waiting;  // a state is a square (row, column)
    waiting.push(start);
    while (!waiting.empty()) {
        auto [r, c] = waiting.front();
        waiting.pop();
        if (pair{r, c} == goal) break;  // the first time the goal leaves the queue, its distance is final
        for (auto [dr, dc] : jumps) {   // the rule that makes the neighbours
            int nr = r + dr, nc = c + dc;
            if (nr >= 0 && nr < n && nc >= 0 && nc < n && dist[nr][nc] == -1) {
                dist[nr][nc] = dist[r][c] + 1;
                waiting.emplace(nr, nc);
            }
        }
    }
    return dist[goal.first][goal.second];  // still -1 if the goal cannot be reached
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time and space.
// * A pair cannot be the key of an unordered_map without a hash of your own. A map<pair<int, int>, int> works,
//   because a pair has an order, and costs O(log n) for each question. A table of n rows is shorter and faster.
// * The table starts with -1 and not with 0: 0 is a real distance, that of the start.
// * front() and pop() are two calls, as for a stack. auto [r, c] copies the square before pop() destroys it.
// * emplace(nr, nc) builds the pair inside the queue. push({nr, nc}) does the same work here.
// <<< HIDE
