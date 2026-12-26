## In C++

In C++ the signature already tells you much about the extra space. A function that takes `const vector<int>&` and
returns a `vector<int>` builds a second one. A function that takes `vector<int>&` and returns nothing works on the
caller's own elements.

```cpp run like=predict1
vector<int> doubled(const vector<int>& nums) {  // O(n) extra space
    vector<int> out;
    for (int x : nums) out.push_back(2 * x);
    return out;
}

void double_in_place(vector<int>& nums) {  // O(1) extra space
    for (int& x : nums) x *= 2;
}

int main() {
    vector<int> a{1, 2, 3};
    vector<int> b = doubled(a);
    cout << show(a) << " " << show(b) << "\n";
    double_in_place(a);
    cout << show(a) << " " << show(b) << "\n";
}
```

`push_back` is amortised O(1), as `append` is. `v.capacity()` tells you how many elements the current block can hold.
When you know the final size, ask for the whole block at once, and nothing is moved later:

```cpp part
vector<int> out;
out.reserve(nums.size());  // the capacity is n now, the size is still 0
```

The step budget is larger than in Python: count on 10^8 to 10^9 simple steps per second. So O(n²) is still fine for n
up to about 20 000. For n = 10^5 it is 10^10 steps, and that is too slow in C++ too.

Three things to know:

- A parameter `vector<int> nums` without `&` costs O(n) extra space, even if the function only reads it. In a recursive
  function every waiting call holds a copy of its own.
- Recursion itself uses memory: one frame for each waiting call. The stack often has 8 MB, on Windows 1 MB. A
  recursion that goes 10^6 calls deep can end the program, with no exception to catch.
- `vector<int>` needs 4 bytes per element, so 10^6 numbers are 4 MB. `vector<bool>` packs 8 flags into one byte. The
  price is that its elements are not real `bool`s: `for (auto& flag : flags)` does not compile.
