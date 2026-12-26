// lbs06 · The Smallest Truck
#include "gym.hpp"

long long smallest_truck(const vector<int>& weights, int days) {
    auto feasible = [&](long long capacity) {
        int used = 1;
        long long load = 0;
        for (int w : weights) {
            if (load + w > capacity) {
                ++used;
                load = 0;
            }
            load += w;
        }
        return used <= days;
    };
    long long capacity = *max_element(weights.begin(), weights.end());
    while (!feasible(capacity)) ++capacity;
    return capacity;
}
