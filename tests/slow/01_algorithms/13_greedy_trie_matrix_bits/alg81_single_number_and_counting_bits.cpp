// alg81 · Single Number and Counting Bits
#include "gym.hpp"

int single_number(const vector<int>& nums) {
    for (int x : nums)
        if (count(nums.begin(), nums.end(), x) == 1) return x;
    return 0;
}

vector<int> count_bits(int n) {
    vector<int> bits;
    for (int i = 0; i <= n; ++i) {
        int ones = 0;
        for (int x = i; x > 0; x /= 2) ones += x % 2;
        bits.push_back(ones);
    }
    return bits;
}
