+++
id = "cpp1"
title = "Copies and references"
minutes = 35
tier = "core"
requires = []
leads_to = ["alg79"]
summary = "Know when C++ copies a container and when a function or a loop works on the original."
+++

**After this lesson you can** say for every parameter, loop variable and return value whether it is a copy or the
original, and what the copy costs.

## Start with a guess

::: predict
`show` turns a container into text, for example `[1, 2, 3]`. What does this program print?

```cpp
int main() {
    vector<int> a{1, 2, 3};
    vector<int> b = a;
    vector<int>& c = a;
    b.push_back(4);
    c.push_back(5);
    cout << show(a) << " " << show(b) << "\n";
}
```

`b = a` makes a second vector with the same elements. From then on the two have nothing to do with each other. `c` is
a **reference**: another name for `a`. What you do to `c`, you do to `a`.
:::

The programs in these lessons leave out the lines at the top of the file. The gym puts them there for you, in lessons
and in exercises: `#include "gym.hpp"` brings the usual headers, `using namespace std`, the node types and `show`. In
an interview without the gym, write `#include <bits/stdc++.h>` (GCC) or the headers you need, and `using namespace std;`.

## A variable is its value

In C++ a variable **is** the object, not a label on it. Assigning, passing and returning all copy the value unless the
type says otherwise. For an `int` that costs nothing. For a vector with n elements it costs n steps and n elements of
memory.

This is the opposite of Python and Java, where `b = a` gives one list two names.

| you write | what `x` is | cost |
|---|---|---|
| `vector<int> x = a;` | a new vector, a copy of `a` | n steps |
| `vector<int>& x = a;` | `a` itself, under a second name | none |
| `const vector<int>& x = a;` | `a` itself, and you promise not to change it | none |
| `auto x = a;` | a copy: `auto` never adds the `&` | n steps |

## Parameters

The type of a parameter decides what the function gets.

```cpp run
void by_value(vector<int> v) { v.push_back(99); }
void by_reference(vector<int>& v) { v.push_back(99); }
int total(const vector<int>& v) {
    int sum = 0;
    for (int x : v) sum += x;
    return sum;
}

int main() {
    vector<int> nums{1, 2};
    by_value(nums);
    cout << show(nums) << "\n";
    by_reference(nums);
    cout << show(nums) << "\n";
    cout << total(nums) << "\n";
}
```

A rule that is right almost every time:

- **`const T&`** when you only read a vector, string or map.
- **`T&`** when the function must change the caller's object ("in place").
- **`T`** for numbers, characters, `bool` and pointers, and when you need a copy of your own anyway.

::: quiz
A recursive function checks whether a string is a palindrome. For a string of n characters it calls itself n/2 times.

```cpp
bool is_palindrome(string s, int lo, int hi) {
    if (lo >= hi) return true;
    return s[lo] == s[hi] && is_palindrome(s, lo + 1, hi - 1);
}
```

What does it cost?

- [ ] O(n) time, because every call does one comparison :: Look at the parameter list as well as at the body. What happens to `s` at each call?
- [x] O(n²) time and memory, because every call copies the string :: Right. n/2 calls, each with its own copy of n characters, and all copies are alive at the deepest point. `const string& s` makes it O(n).
- [ ] O(log n) time, because the range shrinks from both ends :: The range shrinks by two characters per call, it does not halve.
- [ ] It does not compile, a string cannot be passed like this :: It compiles without a warning. That is what makes this mistake easy to miss.
:::

## Loops

The loop variable follows the same rule: without `&` it is a copy of the element.

::: predict
What does this program print?

```cpp
int main() {
    vector<int> v{1, 2, 3};
    for (int x : v) x *= 10;
    cout << show(v) << "\n";
    for (int& x : v) x *= 10;
    cout << show(v) << "\n";
}
```

The first loop multiplies a copy and throws it away. The second one works on the elements.
:::

For elements that are large themselves, the copy also costs time: `for (auto row : grid)` copies every row. Write
`for (const auto& row : grid)` to read and `for (auto& row : grid)` to change.

::: quiz
`grid` is a `vector<vector<int>>&` with r rows of c cells. You want to set every cell to 0. Which loop does it?

- [ ] `for (auto row : grid) for (auto& cell : row) cell = 0;` :: `cell` is a real element, but of which row? Look at what `row` is.
- [ ] `for (auto& row : grid) for (auto cell : row) cell = 0;` :: Now `row` is the real row. What is `cell`?
- [x] `for (auto& row : grid) for (auto& cell : row) cell = 0;` :: Yes. Both loops need the `&`: one missing `&` anywhere on the way, and you change a copy.
- [ ] `for (const auto& row : grid) for (auto& cell : row) cell = 0;` :: This one does not compile. `const` on the row makes its cells read-only too.
:::

## Return values

Returning a vector by value is cheap. The compiler builds the result directly in the caller's variable, or **moves** it:
the new vector takes over the memory of the old one, which costs a few steps whatever its length. So write
`vector<int> result; ... return result;` and do not worry.

What you must never return is a reference or a pointer to a local variable. The variable is gone when the function
ends, and the reference points at memory that now belongs to somebody else.

```cpp
vector<int> evens(const vector<int>& nums) {  // by value: right and cheap
    vector<int> result;
    for (int x : nums)
        if (x % 2 == 0) result.push_back(x);
    return result;
}
```

::: explain
A colleague writes `vector<int>& evens(const vector<int>& nums)` (with a `&` after the return type) "to avoid copying
the result". What goes wrong, and why is there nothing to avoid?
---
The function would return a reference to its local vector, which is destroyed when the function ends. The caller then
reads memory that is no longer valid, and that is undefined behaviour: it may even seem to work. Returning by value
does not copy here. The result is built in place or moved, at a constant cost.
:::

## Your turn

::: exercise lcpp01 complete
The function changes the caller's vector. Fill in the loop, and mind what your loop variable is.
:::

::: exercise lcpp02 write
A vector of rows. Decide what the row in your loop has to be: a copy or the original?
:::

## The Python you will meet in this course

The lessons after this module show their ideas with short Python programs, and you will be able to read them with
this table.

| Python | C++ |
|---|---|
| `def f(nums):` and indentation | a function; the indented lines are its body, without braces |
| `nums = [4, 7]`, `nums.append(1)`, `len(nums)` | `vector`, `push_back`, `size` |
| `for x in nums:` | `for (int x : nums)` |
| `for i in range(n):` / `range(a, b)` | `for (int i = 0; i < n; ++i)` / from `a` up to `b - 1` |
| `for i, x in enumerate(nums):` | the index and the element together |
| `nums[-1]`, `nums[1:3]` | the last element; a copy of the elements 1 and 2 |
| `seen = set()`, `x in seen` | `unordered_set`, `contains` |
| `count = {}`, `count[x] = 1`, `count.get(x, 0)` | `unordered_map`; the last one gives 0 when `x` is missing |
| `a, b = b, a` | `swap(a, b)` |
| `x // 2`, `x ** 2` | division rounded down, power |
| `None`, `True`, `and`, `or`, `not` | `nullptr` or an empty `optional`, `true`, `&&`, `\|\|`, `!` |
| `[x * 2 for x in nums if x > 0]` | a loop that builds a new vector |

One difference matters for this lesson: in Python `b = a` never copies a list. Both names refer to the same one.
