// alg77 · Jump Game
#include "gym.hpp"

bool can_jump(const vector<int>& nums) {
    int n = nums.size();
    vector<char> reachable(n);
    reachable[0] = true;
    for (int i = 0; i < n; ++i)
        if (reachable[i])
            for (int j = i + 1; j <= min(n - 1, i + nums[i]); ++j) reachable[j] = true;
    return reachable[n - 1];
}
