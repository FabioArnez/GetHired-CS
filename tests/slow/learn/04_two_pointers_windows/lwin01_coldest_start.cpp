// lwin01 · Where the Coldest Stretch Starts
#include "gym.hpp"

int coldest_start(const vector<int>& temps, int k) {
    long long best_total = LLONG_MAX;
    int best_start = 0;
    for (int s = 0; s + k <= ssize(temps); ++s) {
        long long total = accumulate(temps.begin() + s, temps.begin() + s + k, 0LL);
        if (total < best_total) {
            best_total = total;
            best_start = s;
        }
    }
    return best_start;
}
