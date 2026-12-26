// lstk06 · The Steadiest Stretch
#include "gym.hpp"

int smallest_spread(const vector<int>& readings, int k) {
    int best = INT_MAX;
    for (int i = 0; i + k <= ssize(readings); ++i) {
        auto [low, high] = minmax_element(readings.begin() + i, readings.begin() + i + k);
        best = min(best, *high - *low);
    }
    return best;
}
