// lheap06 · Every Third Item Is Free
#include "gym.hpp"

vector<long long> amounts_to_pay(const vector<int>& prices) {
    vector<int> basket;
    vector<long long> amounts;
    for (int price : prices) {
        basket.insert(upper_bound(basket.begin(), basket.end(), price), price);
        long long to_pay = 0;  // adds the basket up again after every scan
        for (int i = ssize(basket) / 3; i < ssize(basket); ++i) to_pay += basket[i];
        amounts.push_back(to_pay);
    }
    return amounts;
}
