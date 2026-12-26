// alg59 · Network Delay Time
#include "gym.hpp"

int network_delay_time(const vector<vector<int>>& times, int n, int k) {
    vector<int> dist(n + 1, 1'000'000'000);
    dist[k] = 0;
    for (bool changed = true; changed;) {  // Bellman-Ford
        changed = false;
        for (const auto& edge : times) {
            if (dist[edge[0]] + edge[2] < dist[edge[1]]) {
                dist[edge[1]] = dist[edge[0]] + edge[2];
                changed = true;
            }
        }
    }
    int last = *max_element(dist.begin() + 1, dist.end());
    return last == 1'000'000'000 ? -1 : last;
}
