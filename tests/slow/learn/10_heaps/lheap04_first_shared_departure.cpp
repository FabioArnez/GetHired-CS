// lheap04 · The First Shared Departure
#include "gym.hpp"

optional<int> first_shared_departure(const vector<vector<int>>& timetables) {
    vector<int> all;  // reads every timetable to its end
    for (const auto& times : timetables) all.insert(all.end(), times.begin(), times.end());
    sort(all.begin(), all.end());
    auto it = adjacent_find(all.begin(), all.end());
    if (it == all.end()) return nullopt;
    return *it;
}
