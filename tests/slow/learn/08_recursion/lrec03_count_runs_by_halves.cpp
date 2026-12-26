// lrec03 · Count the Runs, by Halves
#include "gym.hpp"

int count_runs(vector<int> nums, int lo, int hi) {  // without the &: every call copies the whole vector
    if (lo == hi) return 1;
    int mid = lo + (hi - lo) / 2;
    int left = count_runs(nums, lo, mid);
    int right = count_runs(nums, mid + 1, hi);
    return nums[mid] == nums[mid + 1] ? left + right - 1 : left + right;
}
