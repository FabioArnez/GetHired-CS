// lpy11 · Players Ahead on the Leaderboard
#include "gym.hpp"

int players_ahead(const vector<int>& scores, int score) {
    int ahead = 0;
    while (ahead < ssize(scores) && scores[ahead] > score) ++ahead;
    return ahead;
}
