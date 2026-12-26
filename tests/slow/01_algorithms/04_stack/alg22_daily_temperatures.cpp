// alg22 · Daily Temperatures
#include "gym.hpp"

vector<int> daily_temperatures(const vector<int>& temps) {
    vector<int> wait(temps.size());
    for (int i = 0; i < ssize(temps); ++i) {
        for (int j = i + 1; j < ssize(temps); ++j) {
            if (temps[j] > temps[i]) {
                wait[i] = j - i;
                break;
            }
        }
    }
    return wait;
}
