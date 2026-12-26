// lstk03 · A Discount From the Next Cheaper Item
#include "gym.hpp"

vector<int> final_prices(const vector<int>& prices) {
    vector<int> result = prices;
    for (int i = 0; i < ssize(prices); ++i) {
        for (int j = i + 1; j < ssize(prices); ++j) {
            if (prices[j] <= prices[i]) {
                result[i] = prices[i] - prices[j];
                break;
            }
        }
    }
    return result;
}
