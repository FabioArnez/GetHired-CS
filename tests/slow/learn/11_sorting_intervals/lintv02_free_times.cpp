// lintv02 · Free Times in a Working Day
#include "gym.hpp"

vector<vector<long long>> free_times(const vector<vector<long long>>& bookings, long long opens, long long closes) {
    vector<pair<long long, long long>> rest;
    for (const auto& b : bookings) rest.push_back({b[0], b[1]});
    vector<vector<long long>> free;
    long long far = opens;
    for (size_t k = 0; k < rest.size(); ++k) {
        size_t next = k;  // look for the booking that starts next, among all that are left
        for (size_t i = k + 1; i < rest.size(); ++i)
            if (rest[i].first < rest[next].first) next = i;
        swap(rest[k], rest[next]);
        if (rest[k].first > far) free.push_back({far, rest[k].first});
        far = max(far, rest[k].second);
    }
    if (far < closes) free.push_back({far, closes});
    return free;
}
