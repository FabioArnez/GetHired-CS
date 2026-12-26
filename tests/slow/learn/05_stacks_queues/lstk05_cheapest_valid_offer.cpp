// lstk05 · The Cheapest Offer Still Valid
#include "gym.hpp"

long long total_cost(const vector<int>& prices, int k) {
    long long total = 0;
    for (int j = 0; j < ssize(prices); ++j)
        total += *min_element(prices.begin() + max(0, j - k + 1), prices.begin() + j + 1);
    return total;
}
