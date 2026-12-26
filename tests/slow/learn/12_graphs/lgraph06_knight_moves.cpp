// lgraph06 · Fewest Moves of a Knight
#include "gym.hpp"

int knight_moves(int n, pair<int, int> start, pair<int, int> goal) {
    vector<pair<int, int>> jumps = {{-2, -1}, {-2, 1}, {-1, -2}, {-1, 2}, {1, -2}, {1, 2}, {2, -1}, {2, 1}};
    vector<int> met = {start.first * n + start.second};  // a list of the squares, searched for every jump
    vector<int> level = met;
    for (int moves = 0; !level.empty(); ++moves) {
        vector<int> next;
        for (int square : level) {
            int r = square / n, c = square % n;
            if (pair{r, c} == goal) return moves;
            for (auto [dr, dc] : jumps) {
                int nr = r + dr, nc = c + dc;
                if (nr < 0 || nr >= n || nc < 0 || nc >= n) continue;
                if (ranges::find(met, nr * n + nc) != met.end()) continue;
                met.push_back(nr * n + nc);
                next.push_back(nr * n + nc);
            }
        }
        level = next;
    }
    return -1;
}
