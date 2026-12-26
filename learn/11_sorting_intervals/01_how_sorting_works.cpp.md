## In C++

The partition of quicksort is the same walk. The vector comes in by reference, so the swaps change the caller's values.

```cpp run like=predict2
int partition(vector<int>& nums, int lo, int hi) {
    int pivot = nums[hi];
    int i = lo;  // the boundary: everything before it is smaller than the pivot
    for (int j = lo; j < hi; ++j) {
        if (nums[j] < pivot) {
            swap(nums[i], nums[j]);
            ++i;
        }
    }
    swap(nums[i], nums[hi]);  // the pivot goes to its final position
    return i;
}

int main() {
    vector<int> nums = {6, 1, 8, 3, 9, 4};
    int p = partition(nums, 0, 5);
    cout << p << " " << show(nums) << "\n";
}
```

In practice you call the library, and you choose the call by what you need:

```cpp
vector<string> words = {"pear", "fig", "plum", "kiwi"};
auto shorter = [](const string& a, const string& b) { return a.size() < b.size(); };
sort(words.begin(), words.end(), shorter);         // equal lengths may come out in any order
stable_sort(words.begin(), words.end(), shorter);  // equal lengths keep the order they had
nth_element(words.begin(), words.begin() + 1, words.end());  // only position 1 is right: O(n)
```

Three things to know:

- `sort` is **not** stable, Python's `sorted` is. Sorting by the second key first and then by the first key works only
  with `stable_sort`. Or compare both keys at once: `tie(a.team, a.name) < tie(b.team, b.name)`.
- `nth_element` is the partition used for one position (quickselect). The value at that position is the one that a
  full sort would put there. The two sides are not sorted.
- In a merge sort of your own, `vector<int>(nums.begin(), nums.begin() + mid)` copies a half, like a slice in Python.
  The usual form passes `lo` and `hi` and shares one extra vector between all calls.
