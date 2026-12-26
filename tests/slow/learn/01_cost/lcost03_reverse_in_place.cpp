// lcost03 · Reverse a List In Place
#include "gym.hpp"

void reverse_in_place(vector<int>& nums) {
    for (int i = 0; i < ssize(nums); ++i) {
        int last = nums.back();
        nums.pop_back();
        nums.insert(nums.begin() + i, last);
    }
}
