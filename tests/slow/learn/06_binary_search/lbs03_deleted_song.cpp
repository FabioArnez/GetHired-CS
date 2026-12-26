// lbs03 · The Deleted Song
#include "gym.hpp"

int deleted_position(const vector<int>& before, const vector<int>& after) {
    for (int i = 0; i < ssize(after); ++i)
        if (before[i] != after[i]) return i;
    return after.size();
}
