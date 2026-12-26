## In C++

Counting works the same way: loops in a row add, loops inside loops multiply. Only the lines that hide a loop look
different. Here is the program that watches the count grow.

```cpp run like=run1
int one_loop(int n) {
    int steps = 0;
    for (int i = 0; i < n; ++i) ++steps;
    return steps;
}

long long two_nested_loops(int n) {
    long long steps = 0;  // from n = 46,341 on, n * n does not fit in an int
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j) ++steps;
    return steps;
}

int halving_loop(int n) {
    int steps = 0;
    while (n > 1) {
        n /= 2;  // keep half of what is left, rounded down
        ++steps;
    }
    return steps;
}

int main() {
    cout << "       n   one loop   halving loop   two nested loops\n";
    for (int n : {10, 100, 1000})
        cout << setw(8) << n << setw(11) << one_loop(n) << setw(15) << halving_loop(n) << setw(19)
             << two_nested_loops(n) << "\n";
}
```

These lines show no loop and contain one:

| the line | what it does | cost |
|---|---|---|
| `find(v.begin(), v.end(), x)`, `*max_element(v.begin(), v.end())` | reads the elements one by one | O(n) |
| `v.insert(v.begin(), x)`, `v.erase(v.begin())` | moves every element one place | O(n) |
| `auto w = v;`, a parameter `vector<int> v` | copies every element | O(n) |
| `s.substr(i, k)` | copies k characters | O(k) |

Three things to know:

- A step counter can overflow. For n = 10^5, two nested loops make 10^10 steps, and an `int` ends at about 2 * 10^9.
  Count in `long long`, and remember that `n * n` with two `int`s overflows before the result is stored anywhere.
- `s += c` changes the string in place: O(1), amortized. The warning of the lesson about `+=` is about Python. In C++
  the slow form is `s = s + c`, which builds a new string every time.
- An optimizing compiler may replace a loop such as `one_loop` by a formula. A timing then shows almost nothing for
  every n. That is one more reason to count steps and not seconds.
