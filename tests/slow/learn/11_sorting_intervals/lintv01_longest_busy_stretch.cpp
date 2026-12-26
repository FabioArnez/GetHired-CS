// lintv01 · The Longest Busy Stretch
#include "gym.hpp"

long long longest_busy_stretch(const vector<vector<long long>>& bookings) {
    vector<pair<long long, long long>> rest;
    for (const auto& b : bookings) rest.push_back({b[0], b[1]});
    long long best = 0, first = 0, far = 0;
    for (size_t k = 0; k < rest.size(); ++k) {
        size_t next = k;  // look for the booking that starts next, among all that are left
        for (size_t i = k + 1; i < rest.size(); ++i)
            if (rest[i].first < rest[next].first) next = i;
        swap(rest[k], rest[next]);
        if (k == 0 || rest[k].first > far) tie(first, far) = rest[k];
        far = max(far, rest[k].second);
        best = max(best, far - first);
    }
    return best;
}
