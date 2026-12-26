// alg07 · Longest Consecutive Sequence
#include "gym.hpp"

int longest_consecutive(const vector<int>& nums) {
    unordered_set<int> present(nums.begin(), nums.end());
    int best = 0;
    for (int v : present) {  // walks up from every value, not only from the start of a run
        int end = v + 1;
        while (present.contains(end)) ++end;
        best = max(best, end - v);
    }
    return best;
}
