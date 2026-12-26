// alg06 · Product of Array Except Self
#include "gym.hpp"

vector<int> product_except_self(const vector<int>& nums) {
    vector<int> out;
    for (size_t i = 0; i < nums.size(); ++i) {
        int product = 1;
        for (size_t j = 0; j < nums.size(); ++j)
            if (i != j) product *= nums[j];
        out.push_back(product);
    }
    return out;
}
