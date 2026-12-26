// lgreedy01 · Round Trip on a Ring Road
#include "gym.hpp"

// Drives from every station in turn until one drive gets round.
optional<int> round_trip_start(const vector<int>& fuel, const vector<int>& cost) {
    int n = fuel.size();
    for (int start = 0; start < n; ++start) {
        long long tank = 0;
        int legs = 0;
        for (int i = start; legs < n && tank >= 0; ++legs) {
            tank += fuel[i] - cost[i];
            if (++i == n) i = 0;
        }
        if (tank >= 0) return start;
    }
    return nullopt;
}
