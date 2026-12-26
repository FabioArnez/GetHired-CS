## In C++

The three parts look the same. What differs is the bottom of the stack: C++ does not count frames, and there is no
`RecursionError`.

```cpp run like=trace1
int digit_sum(int n) {
    if (n < 10) return n;          // 1. base case: one digit is its own sum
    int rest = digit_sum(n / 10);  // 2. smaller call: the number without its last digit
    return n % 10 + rest;          // 3. one step: add the last digit
}

int main() {
    cout << digit_sum(52836) << "\n";
}
```

A list that holds numbers and lists needs a type that says which of the two an item is. Interviews use one like this:

```cpp
struct Item {
    bool is_list;
    int number;          // if it is not a list
    vector<Item> items;  // if it is a list
};

int count_value(const vector<Item>& items, int target) {
    int count = 0;
    for (const Item& item : items) {                             // the loop goes across one list
        if (item.is_list) count += count_value(item.items, target);  // the recursion goes down
        else if (item.number == target) ++count;
    }
    return count;
}
```

Four things to know:

- A recursion that goes too deep is a **stack overflow**. The program crashes, and no `catch` can stop that. The main
  thread usually has 8 MB on Linux and macOS and 1 MB on Windows. A small function gets about 100 000 frames deep, a
  hundred times more than in Python, but not a million.
- Write `const vector<int>&` for a parameter that goes down. Without the `&`, every call copies the whole vector: the
  cost of `nums[1:]` in Python, hidden in one missing character.
- A `vector<Item>` inside `Item` is allowed, because a vector stores its elements elsewhere. A field `Item inner;` is
  not: the struct would have to contain itself.
- With `-O2`, compilers often turn a call that is the very last action into a loop. The language does not promise it.
  If the depth can be 10^6, write the loop or keep your own `stack`.
