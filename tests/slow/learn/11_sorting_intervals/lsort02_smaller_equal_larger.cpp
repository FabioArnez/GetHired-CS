// lsort02 · Smaller, Equal, Larger
#include "gym.hpp"

// gym: changes its arguments
pair<int, int> three_way(vector<int>& nums, int pivot) {
    int lo = 0, mid = 0, hi = nums.size();
    while (mid < hi) {
        int x = nums[mid];
        if (x == pivot) {
            ++mid;
            continue;
        }
        nums.erase(nums.begin() + mid);  // moves all the values behind it
        if (x < pivot) {
            nums.insert(nums.begin(), x);
            ++lo;
            ++mid;
        } else {
            nums.push_back(x);
            --hi;
        }
    }
    return {lo, mid};
}
