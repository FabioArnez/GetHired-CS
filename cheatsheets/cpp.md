# C++ cheat sheet

C++20 for data structures and algorithms. The snippets assume the lines below; the gym puts them there for you with
`#include "gym.hpp"`. A comment `// -> value` shows what the line gives. For the patterns themselves (when to use a
window, a heap, a stack), see the Algorithms sheet: they are the same in every language.

```cpp part
#include <bits/stdc++.h>  // GCC only; otherwise <vector>, <string>, <unordered_map>, <algorithm>, ...
using namespace std;
```

## Which container

| Container | Cheap | Expensive |
|---|---|---|
| `vector` | `v[i]`, `push_back`, `pop_back`: O(1) | `insert`, `erase`, `find`: O(n) |
| `string` | `s[i]`, `s += c`: O(1) | `substr`, `s + t`, `find`: O(n) |
| `deque` | `v[i]`, both ends: O(1) | `insert` in the middle: O(n) |
| `unordered_map`, `unordered_set` | `contains`, `find`, `[]`, `insert`, `erase`: O(1) on average | no order |
| `map`, `set` | all of these: O(log n), keys sorted, `lower_bound` | slower than the hash tables |
| `priority_queue` | `top`: O(1); `push`, `pop`: O(log n) | only the top is visible |
| `list` | `splice`, `erase` with an iterator: O(1) | no index |

## Python to C++

| Python | C++ |
|---|---|
| `nums = [0] * n` | `vector<int> nums(n);` |
| `grid = [[0] * c for _ in range(r)]` | `vector<vector<int>> grid(r, vector<int>(c));` |
| `nums.append(x)`, `nums.pop()`, `nums[-1]` | `nums.push_back(x);`, `nums.pop_back();`, `nums.back()` |
| `len(nums)` | `nums.size()` (unsigned), `ssize(nums)` (signed) |
| `for i, x in enumerate(nums)` | `for (int i = 0; i < ssize(nums); ++i)` |
| `for k, v in d.items()` | `for (auto& [k, v] : d)` |
| `x in seen`, `seen.add(x)` | `seen.contains(x)`, `seen.insert(x);` |
| `d.get(k, 0)` | `d.contains(k) ? d[k] : 0` |
| `count[x] += 1` with a `Counter` | `++count[x];` |
| `heapq` (smallest first) | `priority_queue<int, vector<int>, greater<int>>` |
| `sorted(nums, reverse=True)` | `sort(nums.begin(), nums.end(), greater<int>());` |
| `bisect_left(nums, x)` | `lower_bound(nums.begin(), nums.end(), x) - nums.begin()` |
| `a, b = b, a` | `swap(a, b);` |
| `float("inf")` | `INT_MAX`, `LLONG_MAX`, or `numeric_limits<double>::infinity()` |
| `x // 2` for a negative `x` | `/` rounds towards zero, Python rounds down |

## Parameters and loops

| You want | Write |
|---|---|
| to read a container | `const vector<int>& nums` |
| to change the caller's container | `vector<int>& nums` |
| a copy of your own | `vector<int> nums` |
| to read the elements | `for (int x : nums)`, `for (const auto& row : grid)` |
| to change the elements | `for (int& x : nums)`, `for (auto& row : grid)` |

## vector

```cpp
vector<int> v{3, 1, 2};
v.push_back(5);
v.size();                                  // -> 4
v.back();                                  // -> 5
v.pop_back();
vector<int>(3, 7);                         // -> [7, 7, 7]
vector<int>(v.begin() + 1, v.end());       // -> [1, 2]  a copy of a part
v.insert(v.begin(), 9);                    // O(n)
v;                                         // -> [9, 3, 1, 2]
v.erase(v.begin() + 1);                    // O(n)
v;                                         // -> [9, 1, 2]
reverse(v.begin(), v.end());
v;                                         // -> [2, 1, 9]
ranges::max(v);                            // -> 9
accumulate(v.begin(), v.end(), 0LL);       // -> 12  the 0LL makes the sum 64 bits wide
count(v.begin(), v.end(), 1);              // -> 1
find(v.begin(), v.end(), 9) - v.begin();   // -> 2
erase_if(v, [](int x) { return x < 2; });  // remove all that match, O(n)
v;                                         // -> [2, 9]
v == vector<int>{2, 9};                    // -> true
```

Remove duplicates from a sorted vector: `v.erase(unique(v.begin(), v.end()), v.end());`

## string and characters

```cpp
string s = "banana";
s.substr(1, 3);                   // -> "ana"  position and LENGTH, not an end
s.find("nan");                    // -> 2
s.find('x') == string::npos;      // -> true  not found
s += '!';                         // in place; s = s + '!' copies
s.back();                         // -> '!'
s.starts_with("ban");             // -> true
'c' - 'a';                        // -> 2  characters are small numbers
char('a' + 2);                    // -> 'c'
isdigit('7') != 0;                // -> true  also isalpha, isalnum, isspace
char(tolower('Q'));               // -> 'q'
to_string(42);                    // -> "42"
stoi("-17");                      // -> -17  stoll for long long
string(3, 'x');                   // -> "xxx"
"abc"s < "abd"s;                  // -> true  dictionary order
```

Split at spaces: `istringstream in(line); for (string word; in >> word;) words.push_back(word);`

A counter for lower-case letters is an array: `array<int, 26> count{}; ++count[c - 'a'];`. It can be a key of a `map`.

## Hash map and hash set

```cpp
unordered_map<string, int> count;
++count["a"];                               // [] inserts a missing key with the value 0
count["a"];                                 // -> 1
count.contains("b");                        // -> false  asks without inserting
auto it = count.find("a");                  // one lookup for "is it there?" and "what is it?"
it != count.end() ? it->second : 0;         // -> 1
count.erase("a");
count.size();                               // -> 0
unordered_map<int, vector<string>> groups;
groups[2].push_back("to");                  // a new group starts empty
groups;                                     // -> {2: ["to"]}
unordered_set<int> seen{1, 2};
seen.insert(2).second;                      // -> false  it was there already
```

`pair` and `vector` have no hash function. Use a `map`, or make one number of the key: `row * cols + col`.

## Ordered map and set

```cpp
map<int, string> m{{10, "a"}, {20, "b"}, {30, "c"}};
m.begin()->first;                          // -> 10  the smallest key
m.rbegin()->first;                         // -> 30  the largest key
m.lower_bound(15)->first;                  // -> 20  the first key that is not less than 15
m.upper_bound(20)->first;                  // -> 30  the first key that is greater than 20
prev(m.lower_bound(15))->first;            // -> 10  the last key below 15; check begin() first
set<int> s{3, 1, 2};
s;                                         // -> {1, 2, 3}
*s.begin();                                // -> 1
multiset<int> bag{5, 5, 7};
bag.erase(bag.find(5));                    // one of them; bag.erase(5) removes all
bag;                                       // -> {5, 7}
```

## Stack, queue, deque

`pop()` returns nothing: read first, then pop. On an empty container both are undefined behaviour.

```cpp
stack<int> st;
st.push(1);
st.push(2);
st.top();              // -> 2
st.pop();
queue<int> q;
q.push(1);
q.push(2);
q.front();             // -> 1
q.pop();
deque<int> d{1, 2, 3};
d.push_front(0);
d.pop_back();
d;                     // -> [0, 1, 2]
```

A `vector` with `push_back`, `back` and `pop_back` is a stack that you can also look into.

## Heap

```cpp
priority_queue<int> largest;                                 // largest on top
for (int x : {4, 9, 2}) largest.push(x);
largest.top();                                               // -> 9
priority_queue<int, vector<int>, greater<int>> smallest;     // smallest on top
for (int x : {4, 9, 2}) smallest.push(x);
smallest.top();                                              // -> 2
using Entry = pair<long long, int>;                          // (distance, node): compared by distance first
priority_queue<Entry, vector<Entry>, greater<Entry>> todo;
todo.push({5, 1});
auto [dist, node] = todo.top();
dist;                                                        // -> 5
```

With a comparison of your own, the element that compares as larger comes out first:
`auto later = [](const Job& a, const Job& b) { return a.end > b.end; }; priority_queue<Job, vector<Job>, decltype(later)> jobs;`

## Sorting

The comparison says when `a` comes before `b`. It must be strict: `false` for equal elements, so never `<=`.

```cpp
vector<int> v{3, 1, 2};
sort(v.begin(), v.end());                                       // O(n log n)
v;                                                              // -> [1, 2, 3]
sort(v.begin(), v.end(), greater<int>());
v;                                                              // -> [3, 2, 1]
vector<pair<string, int>> p{{"b", 1}, {"a", 2}, {"c", 2}};
sort(p.begin(), p.end(), [](const auto& a, const auto& b) {
    if (a.second != b.second) return a.second > b.second;       // large numbers first
    return a.first < b.first;                                   // then by name
});
p;                                                              // -> [("a", 2), ("c", 2), ("b", 1)]
nth_element(v.begin(), v.begin() + 1, v.end());                 // O(n): only position 1 is right
v[1];                                                           // -> 2
```

`sort` may exchange equal elements, `stable_sort` keeps their order.

## Binary search

On a sorted vector:

```cpp
vector<int> v{10, 20, 20, 30};
lower_bound(v.begin(), v.end(), 20) - v.begin();    // -> 1  first element >= 20
upper_bound(v.begin(), v.end(), 20) - v.begin();    // -> 3  first element > 20
binary_search(v.begin(), v.end(), 25);              // -> false
lower_bound(v.begin(), v.end(), 99) == v.end();     // -> true  check this before you use *
```

The smallest value for which a condition holds, when it is false up to some point and true from there on:

```cpp
template <class Condition>
long long first_true(long long lo, long long hi, Condition ok) {  // the answer lies in [lo, hi]
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;  // no overflow
        if (ok(mid)) hi = mid;
        else lo = mid + 1;
    }
    return lo;
}
```

## Pair, tuple, optional, struct

```cpp
pair<int, string> p{1, "x"};
p.first;                                // -> 1
auto [number, name] = p;                // take apart
name;                                   // -> "x"
tuple<int, int, int> t{3, 1, 2};
get<0>(t);                              // -> 3
t < tuple{3, 2, 0};                     // -> true  compared from the front
optional<int> found;
found.has_value();                      // -> false
found = 7;
*found;                                 // -> 7
found.value_or(-1);                     // -> 7
```

## Lambdas and recursion

```cpp
int factor = 3;
auto times = [&](int x) { return x * factor; };              // [&]: sees the variables around it
times(5);                                                    // -> 15
function<int(int)> fib = [&](int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); };
fib(10);                                                     // -> 55
auto depth = [&](auto&& self, int n) -> int { return n == 0 ? 0 : 1 + self(self, n - 1); };
depth(depth, 4);                                             // -> 4  faster than std::function
```

## Numbers and bits

| Type | Range |
|---|---|
| `int` | about ±2.1 * 10^9 (`INT_MIN`, `INT_MAX`) |
| `long long` | about ±9.2 * 10^18 (`LLONG_MIN`, `LLONG_MAX`) |
| `size_t` | 0 to 1.8 * 10^19: `v.size() - 1` is huge when `v` is empty |

```cpp
7 / 2;                                          // -> 3
-7 / 2;                                         // -> -3  towards zero
-7 % 3;                                         // -> -1  the sign of the left number
((-7 % 3) + 3) % 3;                             // -> 2  never negative
1LL * 100000 * 100000;                          // -> 10000000000  1LL makes the product 64 bits wide
min(3, 5);                                      // -> 3  both of the same type
max({3, 9, 5});                                 // -> 9
gcd(12, 18);                                    // -> 6  also lcm
6 & 3;                                          // -> 2
6 | 3;                                          // -> 7
6 ^ 3;                                          // -> 5
1 << 4;                                         // -> 16
(6 >> 1) & 1;                                   // -> 1  bit 1 of 6
popcount(13u);                                  // -> 3  needs an unsigned number, C++20
12 & -12;                                       // -> 4  the lowest set bit
```

## Lists and trees

Given by the gym, as on interview sites. Ask who frees the nodes; the gym does not mind.

```cpp part
struct ListNode { int val; ListNode* next; };                    // ListNode(val, next)
struct TreeNode { int val; TreeNode* left; TreeNode* right; };   // TreeNode(val, left, right)
```

```cpp
ListNode* reversed(ListNode* head) {
    ListNode* before = nullptr;
    while (head) {
        ListNode* rest = head->next;  // save it before the arrow turns
        head->next = before;
        before = head;
        head = rest;
    }
    return before;
}


ListNode* without(ListNode* head, int value) {
    ListNode dummy(0, head);  // a node in front, so that the first one is no special case
    for (ListNode* p = &dummy; p->next;) {
        if (p->next->val == value) p->next = p->next->next;
        else p = p->next;
    }
    return dummy.next;
}


int height(const TreeNode* node) {
    if (!node) return 0;
    return 1 + max(height(node->left), height(node->right));
}
```

## Templates

Breadth-first search on a grid, distances from a start:

```cpp
vector<vector<int>> distances(const vector<string>& grid, int row, int col) {
    int rows = grid.size(), cols = grid[0].size();
    vector<vector<int>> dist(rows, vector<int>(cols, -1));  // -1: not reached
    queue<pair<int, int>> todo;
    dist[row][col] = 0;
    todo.push({row, col});
    while (!todo.empty()) {
        auto [r, c] = todo.front();
        todo.pop();
        for (auto [dr, dc] : {pair{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            int nr = r + dr, nc = c + dc;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            if (grid[nr][nc] == '#' || dist[nr][nc] != -1) continue;
            dist[nr][nc] = dist[r][c] + 1;  // mark when it enters the queue, not when it leaves
            todo.push({nr, nc});
        }
    }
    return dist;
}
```

Cheapest paths (Dijkstra) with a heap:

```cpp
vector<long long> cheapest(const vector<vector<pair<int, int>>>& graph, int start) {  // graph[u]: (v, cost)
    vector<long long> dist(graph.size(), LLONG_MAX);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> todo;
    dist[start] = 0;
    todo.push({0, start});
    while (!todo.empty()) {
        auto [d, u] = todo.top();
        todo.pop();
        if (d > dist[u]) continue;  // an old entry
        for (auto [v, cost] : graph[u]) {
            if (d + cost < dist[v]) {
                dist[v] = d + cost;
                todo.push({dist[v], v});
            }
        }
    }
    return dist;
}
```

Union-find:

```cpp
struct UnionFind {
    vector<int> parent, size;
    UnionFind(int n) : parent(n), size(n, 1) { iota(parent.begin(), parent.end(), 0); }
    int find(int x) {
        while (parent[x] != x) x = parent[x] = parent[parent[x]];  // halves the path on the way
        return x;
    }
    bool join(int a, int b) {  // false: they were connected already
        a = find(a), b = find(b);
        if (a == b) return false;
        if (size[a] < size[b]) swap(a, b);
        parent[b] = a;
        size[a] += size[b];
        return true;
    }
};
```

Next greater element with a stack of indices:

```cpp
vector<int> next_greater(const vector<int>& nums) {
    vector<int> result(nums.size(), -1), waiting;  // waiting: indices whose answer is still open
    for (int i = 0; i < ssize(nums); ++i) {
        while (!waiting.empty() && nums[waiting.back()] < nums[i]) {
            result[waiting.back()] = nums[i];
            waiting.pop_back();
        }
        waiting.push_back(i);
    }
    return result;
}
```

## Traps

- `v[i]` outside the vector, `top()` or `pop()` on an empty container, a null pointer, signed overflow, a missing
  `return`: undefined behaviour. The gym stops the program there, other compilers may not.
- `int` times `int` overflows before it is stored in a `long long`. Write `1LL * a * b`.
- `i < v.size() - 1` never ends for an empty `v`. Write `i + 1 < v.size()`.
- Comparing `int` with `size_t`: a negative `int` becomes a huge number.
- `m[key]` inserts. Ask with `contains` or `find`.
- `push_back` may move the elements: references, pointers and iterators into the vector become invalid.
- Erasing in a loop: `it = s.erase(it);`, and `++it` only when nothing was erased. Or `erase_if`.
- `for (auto row : grid)` copies every row, and changes to `row` are lost.
- A local class or variable named like something in `std` (`rank`, `size`, `next`) can clash with
  `using namespace std;`. Rename it.
