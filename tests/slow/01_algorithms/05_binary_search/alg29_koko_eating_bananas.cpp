// alg29 · Koko Eating Bananas
#include "gym.hpp"

int min_eating_speed(const vector<int>& piles, int h) {
    for (int k = 1;; ++k) {
        long long hours = 0;
        for (int p : piles) hours += (p + k - 1) / k;
        if (hours <= h) return k;
    }
}
