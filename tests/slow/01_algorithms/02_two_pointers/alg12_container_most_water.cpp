// alg12 · Container With Most Water
#include "gym.hpp"

int max_area(const vector<int>& heights) {
    int best = 0;
    for (int i = 0; i < ssize(heights); ++i)
        for (int j = i + 1; j < ssize(heights); ++j) best = max(best, (j - i) * min(heights[i], heights[j]));
    return best;
}
