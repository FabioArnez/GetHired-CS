# C++: does it compile, and what does it print?

Small programs, each with one idea that costs people time in an interview. Say whether it compiles, then what it prints or why it is wrong, and only then look.
The standard headers and `using namespace std;` are there already, as in the gym. "Undefined" means that the language promises nothing: the program may print the right answer today and crash tomorrow.

## Copies and references

### Q1. A loop that doubles every number. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    vector<int> xs{1, 2, 3};
    for (auto x : xs) x *= 2;
    cout << xs[0] << ' ' << xs[2];
}
```

<details><summary>Answer</summary>

**It prints** `1 3`

`auto x` is a copy of each element, so the loop doubles copies and throws them away. Write `for (auto& x : xs)` to change the elements, and `for (const auto& x : xs)` to read large ones without copying them.

</details>

### Q2. A function that adds a number to a vector. Does it compile, and what does it print? `[core]`

```cpp
void add(vector<int> xs, int x) { xs.push_back(x); }

int main() {
    vector<int> xs{1, 2, 3};
    add(xs, 4);
    cout << xs.size();
}
```

<details><summary>Answer</summary>

**It prints** `3`

The parameter is a full copy: the call costs $O(n)$ and the caller sees no change. Take `vector<int>& xs` to change the argument, and `const vector<int>& xs` to read it. In a recursion, a container passed by value is a common reason why an $O(n)$ algorithm takes $O(n^2)$.

</details>

### Q3. Reading a number after the vector has grown. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    vector<int> xs{1};
    int& first = xs[0];
    xs.push_back(2);
    cout << first;
}
```

<details><summary>Answer</summary>

**It is undefined.**

It compiles, but `push_back` had to move the elements to a larger block, and `first` still refers to the old one. Every reference, pointer and iterator into a vector is invalid once it grows. Keep the index instead, or call `reserve` first.

</details>

### Q4. A vector that was moved from. Does it compile, and what does it print? `[deep]`

```cpp
int main() {
    vector<int> a{1, 2};
    vector<int> b = move(a);
    cout << a.size() << ' ' << b.size();
}
```

<details><summary>Answer</summary>

**It prints** `0 2`

`b` takes over the memory of `a` in $O(1)$, and a vector that was moved from in this way is empty. For most other types the standard promises only a valid state, not which one, so give a moved-from object a new value before you read it.

</details>

### Q5. A `string_view` of a new string. Does it compile, and what does it print? `[deep]`

```cpp
int main() {
    string_view s = string("a string that is too long for the small buffer");
    cout << s;
}
```

<details><summary>Answer</summary>

**It is undefined.**

A `string_view` owns nothing. The temporary string dies at the end of the line and the view looks at freed memory. A view is fine as a parameter, where the caller's string outlives the call; store a `string`.

</details>

### Q6. Copying a `unique_ptr`. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    auto a = make_unique<int>(7);
    auto b = a;
    cout << *b;
}
```

<details><summary>Answer</summary>

**It does not compile.**

A `unique_ptr` is the only owner of its object, so its copy constructor is deleted. `auto b = move(a);` hands the object over and leaves `a` null. When two owners are really needed, use `shared_ptr`; when `b` only has to look, use `a.get()`.

</details>

## Numbers

### Q7. The last index of an empty vector. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    vector<int> xs;
    cout << (xs.size() - 1 > 0);
}
```

<details><summary>Answer</summary>

**It prints** `1`

`size()` is unsigned, so `0 - 1` wraps around to the largest value there is. This is why `for (size_t i = 0; i < xs.size() - 1; i++)` runs away on an empty vector. Write `i + 1 < xs.size()`, or start from `int n = xs.size();`.

</details>

### Q8. Comparing `-1` with a size. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    vector<int> xs{4, 5};
    int best = -1;
    cout << (best < xs.size());
}
```

<details><summary>Answer</summary>

**It prints** `0`

Before the comparison, `-1` is converted to unsigned and becomes the largest value. Compare with `(int)xs.size()`, or with `ssize(xs)` since C++20.

</details>

### Q9. The middle of two large indexes. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    int lo = 2'000'000'000, hi = 2'100'000'000;
    int mid = (lo + hi) / 2;
    cout << mid;
}
```

<details><summary>Answer</summary>

**It is undefined.**

`lo + hi` is larger than an `int` can hold, and overflow of a signed number is undefined, not a wrap-around. `lo + (hi - lo) / 2` never leaves the range.

</details>

### Q10. A square stored in a `long long`. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    int n = 100'000;
    long long square = n * n;
    cout << square;
}
```

<details><summary>Answer</summary>

**It is undefined.**

The type of `n * n` is decided by its operands, so it overflows as an `int` before it is stored. Widen one operand first: `1LL * n * n`.

</details>

### Q11. Division and remainder of a negative number. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    cout << -7 / 2 << ' ' << -7 % 2;
}
```

<details><summary>Answer</summary>

**It prints** `-3 -1`

Division rounds towards zero, and the remainder takes the sign of the left side. Python prints `-4 1` for `-7 // 2, -7 % 2`. For an index that goes round a ring, write `((i % n) + n) % n`.

</details>

### Q12. A letter plus one. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    char c = 'a';
    cout << c + 1 << ' ' << char(c + 1);
}
```

<details><summary>Answer</summary>

**It prints** `98 b`

Arithmetic on a `char` gives an `int`. That is what makes `c - 'a'` an index from 0 to 25; convert back with `char(...)` when you want the letter.

</details>

### Q13. Adding up halves. Does it compile, and what does it print? `[deep]`

```cpp
int main() {
    vector<double> xs{0.5, 0.5, 0.5};
    cout << accumulate(xs.begin(), xs.end(), 0);
}
```

<details><summary>Answer</summary>

**It prints** `0`

The type of the start value is the type of the sum: with `0` every partial sum is cut to an `int`. Start from `0.0`, and from `0LL` when a sum of `int`s may overflow.

</details>

## Maps, sets and heaps

### Q14. Looking up a word that is not there. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    unordered_map<string, int> count;
    if (count["cat"] == 0) cout << count.size();
}
```

<details><summary>Answer</summary>

**It prints** `1`

`operator[]` inserts a missing key with the value 0. That is handy for counting (`count[word]++`) and wrong for asking: use `count.contains("cat")` or `count.find("cat")`.

</details>

### Q15. Reading from a map that is `const`. Does it compile, and what does it print? `[core]`

```cpp
int price(const map<string, int>& prices, const string& item) { return prices[item]; }

int main() {
    cout << price({{"tea", 3}}, "tea");
}
```

<details><summary>Answer</summary>

**It does not compile.**

`operator[]` may insert, so it does not exist for a `const` map. Use `prices.at(item)`, which throws when the key is missing, or `find`.

</details>

### Q16. A set of points. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    unordered_set<pair<int, int>> seen;
    seen.insert({1, 2});
    cout << seen.size();
}
```

<details><summary>Answer</summary>

**It does not compile.**

The library has no hash for `pair`. In an interview the shortest ways out are `set<pair<int, int>>`, which needs only `<` and costs $O(\log n)$, or one number for each cell: `r * cols + c`.

</details>

### Q17. A struct as the key of a map. Does it compile, and what does it print? `[deep]`

```cpp
struct Point { int x, y; };

int main() {
    map<Point, int> steps;
    steps[{1, 2}] = 3;
    cout << steps.size();
}
```

<details><summary>Answer</summary>

**It does not compile.**

A `map` keeps its keys in order, and `Point` has no `<`. Add `auto operator<=>(const Point&) const = default;` to the struct, which compares `x` and then `y`, or use a `pair` or a `tuple`.

</details>

### Q18. The top of a priority queue. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    priority_queue<int> heap;
    for (int x : {3, 5, 1}) heap.push(x);
    cout << heap.top();
}
```

<details><summary>Answer</summary>

**It prints** `5`

The largest element is on top, the opposite of Python's `heapq`. `pop()` returns nothing, so read `top()` first.

</details>

### Q19. A heap with the smallest number on top. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    priority_queue<int, greater<int>> heap;
    heap.push(3);
    heap.push(1);
    cout << heap.top();
}
```

<details><summary>Answer</summary>

**It does not compile.**

The second template argument is the container that holds the elements, and the comparison is the third: `priority_queue<int, vector<int>, greater<int>>`.

</details>

### Q20. Removing even numbers from a set while walking over it. Does it compile, and what does it print? `[deep]`

```cpp
int main() {
    set<int> s{1, 2, 3, 4};
    for (auto it = s.begin(); it != s.end();)
        it = *it % 2 == 0 ? s.erase(it) : next(it);
    cout << s.size();
}
```

<details><summary>Answer</summary>

**It prints** `2`

`erase` invalidates the iterator that it removes and returns the next one, so this is the right shape of the loop. Calling `s.erase(it)` and then `++it` is undefined. Since C++20, `erase_if(s, pred)` does it in one line.

</details>

## Vectors, strings and algorithms

### Q21. An index one past the end. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    vector<int> xs{1, 2, 3};
    int total = 0;
    for (int i = 0; i <= 3; i++) total += xs[i];
    cout << total;
}
```

<details><summary>Answer</summary>

**It is undefined.**

`xs[3]` does not exist, and `operator[]` does not check. It may print 6, any other number, or crash. `xs.at(i)` checks and throws `out_of_range`.

</details>

### Q22. Removing every 2 with `remove`. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    vector<int> xs{1, 2, 3, 2};
    remove(xs.begin(), xs.end(), 2);
    cout << xs.size();
}
```

<details><summary>Answer</summary>

**It prints** `4`

`remove` moves the elements to keep to the front and returns the new end; it cannot shrink the vector. Finish with `xs.erase(remove(xs.begin(), xs.end(), 2), xs.end())`, or write `erase(xs, 2)` since C++20.

</details>

### Q23. Part of a string. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    string s = "abcdef";
    cout << s.substr(2, 3);
}
```

<details><summary>Answer</summary>

**It prints** `cde`

The arguments are a start and a length, not a start and an end as in Python's `s[2:3]`. For the part from `l` to `r` inclusive write `s.substr(l, r - l + 1)`. It copies, so it costs $O(k)$.

</details>

### Q24. Joining two pieces of text. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    string s = "abc" + "def";
    cout << s;
}
```

<details><summary>Answer</summary>

**It does not compile.**

Both sides are arrays of characters, not strings, and arrays cannot be added. One side has to be a string: `string("abc") + "def"`, or `"abc"s + "def"`.

</details>

### Q25. Setting every element of a `vector<bool>`. Does it compile, and what does it print? `[deep]`

```cpp
int main() {
    vector<bool> seen(3);
    for (auto& x : seen) x = true;
    cout << seen[0];
}
```

<details><summary>Answer</summary>

**It does not compile.**

`vector<bool>` packs its values into bits, and there is no reference to a single bit: the loop gets a temporary stand-in, which `auto&` cannot bind to. Use `auto&&`, or `vector<char>` when you want ordinary elements.

</details>

## Functions and classes

### Q26. A lambda that counts. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    int n = 0;
    auto count = [n]() { n += 1; };
    count();
    cout << n;
}
```

<details><summary>Answer</summary>

**It does not compile.**

`[n]` captures a copy, and the copy is constant inside the lambda. `[&n]` captures the variable itself, and then the program prints 1. With `mutable` it compiles, but it changes only the copy.

</details>

### Q27. A lambda that calls itself. Does it compile, and what does it print? `[core]`

```cpp
int main() {
    auto fact = [&](int n) { return n < 2 ? 1 : n * fact(n - 1); };
    cout << fact(5);
}
```

<details><summary>Answer</summary>

**It does not compile.**

The type of `fact` is still being worked out when its body uses it. Name the type, `function<int(int)> fact = ...`, or pass the lambda to itself: `auto fact = [](auto&& self, int n) -> int { ... self(self, n - 1) ... };`, which is faster.

</details>

### Q28. A `const` method that counts its calls. Does it compile, and what does it print? `[core]`

```cpp
struct Cache {
    int hits = 0;
    int get() const { return ++hits; }
};

int main() {
    Cache c;
    cout << c.get();
}
```

<details><summary>Answer</summary>

**It does not compile.**

A `const` method promises not to change the object, so its fields are constant inside it. Drop the `const`, or mark a field that is not part of the visible state as `mutable`.

</details>
