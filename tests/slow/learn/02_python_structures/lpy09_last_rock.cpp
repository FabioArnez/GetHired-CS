// lpy09 · The Last Rock
#include "gym.hpp"

int last_rock(const vector<int>& weights) {
    vector<int> rocks = weights;
    auto take_heaviest = [&rocks] {
        auto it = max_element(rocks.begin(), rocks.end());
        int weight = *it;
        *it = rocks.back();
        rocks.pop_back();
        return weight;
    };
    while (rocks.size() > 1) {
        int first = take_heaviest(), second = take_heaviest();
        if (first != second) rocks.push_back(first - second);
    }
    return rocks.empty() ? 0 : rocks[0];
}
