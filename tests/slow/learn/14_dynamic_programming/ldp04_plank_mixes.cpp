// ldp04 · Plank Mixes for a Path
#include "gym.hpp"

long long count_mixes(const vector<int>& lengths, int n) {
    vector<long long> ways(n + 1);
    ways[0] = 1;
    for (int plank : lengths) {
        vector<long long> next(n + 1);
        for (int c = 0; c <= n; ++c)  // tries every number of planks of this length: 0, 1, 2, ...
            for (int used = 0; used <= c; used += plank) next[c] += ways[c - used];
        ways = next;
    }
    return ways[n];
}
