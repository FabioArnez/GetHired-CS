// lheap03 · The k Lowest Prices, With Their Shops
#include "gym.hpp"

vector<pair<string, int>> lowest_prices(const vector<pair<string, int>>& quotes, int k) {
    vector<pair<string, int>> sorted;  // every quote so far, in order: making room for one moves all behind it
    for (const auto& quote : quotes) {
        auto place = upper_bound(sorted.begin(), sorted.end(), quote, [](const auto& a, const auto& b) { return a.second < b.second; });
        sorted.insert(place, quote);
    }
    if (ssize(sorted) > k) sorted.resize(k);
    return sorted;
}
