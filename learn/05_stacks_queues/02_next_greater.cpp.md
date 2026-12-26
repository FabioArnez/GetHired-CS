## In C++

The stack is a `vector<int>` of positions. "Never answered" is an empty `optional`.

```cpp run like=trace1
vector<optional<int>> next_greater(const vector<int>& nums) {
    vector<optional<int>> answer(nums.size());  // 4. whoever is never answered keeps nullopt
    vector<int> stack;                          // positions that still wait for a larger value
    for (int j = 0; j < ssize(nums); ++j) {     // 1. walk the input once
        while (!stack.empty() && nums[stack.back()] < nums[j]) {  // 2. answer the waiting items
            answer[stack.back()] = nums[j];
            stack.pop_back();
        }
        stack.push_back(j);                     // 3. then wait yourself
    }
    return answer;
}

int main() {
    cout << show(next_greater({3, 8, 4, 1, 5, 9})) << "\n";
}
```

Three things to know:

- Test `!stack.empty()` first. `&&` does not look at its right side when the left one is false. In the other order,
  `back()` reads an element that does not exist, and the program may go on with a wrong number.
- Many problems in C++ ask for -1 instead of `nullopt`: `vector<int> answer(n, -1);`. Say whether -1 can be a value of the
  input. An answer that is a distance or a position is never negative, so there it is safe.
- The `while` inside the `for` makes no O(n^2): each position is pushed once and popped at most once. `reserve(n)` for the
  stack saves a few copies and does not change that.
