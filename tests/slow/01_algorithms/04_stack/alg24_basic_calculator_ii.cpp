// alg24 · Basic Calculator II
#include "gym.hpp"

long long calculate(const string& s) {
    vector<long long> nums{0};
    vector<char> ops;
    for (char c : s) {
        if (c == ' ') continue;
        if (c >= '0' && c <= '9') {
            nums.back() = nums.back() * 10 + (c - '0');
        } else {
            ops.push_back(c);
            nums.push_back(0);
        }
    }
    auto reduce = [&](size_t i) {  // replaces nums[i] op nums[i + 1] by its value: moves everything behind it
        long long a = nums[i], b = nums[i + 1];
        nums[i] = ops[i] == '+' ? a + b : ops[i] == '-' ? a - b : ops[i] == '*' ? a * b : a / b;
        nums.erase(nums.begin() + i + 1);
        ops.erase(ops.begin() + i);
    };
    for (size_t i = 0; i < ops.size();) {
        if (ops[i] == '*' || ops[i] == '/') reduce(i);
        else ++i;
    }
    while (!ops.empty()) reduce(0);
    return nums[0];
}
