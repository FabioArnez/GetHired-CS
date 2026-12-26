+++
id = "cpp3"
title = "Containers and what they cost"
minutes = 45
tier = "core"
requires = ["cpp1", "cpp2"]
leads_to = ["alg02", "alg04", "alg19"]
summary = "Choose between vector, unordered_map, map, deque and priority_queue, and know the cost of each operation."
+++

**After this lesson you can** pick the container that makes an operation cheap, and use it without its usual traps.

## Start with a guess

::: predict
What does this program print?

```cpp
int main() {
    unordered_map<string, int> age{{"ada", 36}};
    if (age["bob"] == 0) cout << "no bob, ";
    cout << age.size() << "\n";
}
```

`age["bob"]` does not only look. When the key is missing, `[]` **inserts** it with the value 0, and the map has two
entries afterwards. To ask without inserting, use `age.contains("bob")` or `age.find("bob")`.
:::

## The table to know

The costs use the usual names. O(1): the same few steps whatever the size n. O(log n): about 20 steps for a million
elements. O(n): a step per element. The next module explains them from the start.

| container | what it is | cheap | expensive |
|---|---|---|---|
| `vector` | elements in one block | `v[i]`, `push_back`, `pop_back`: O(1) | `insert`, `erase` at the front, `find`: O(n) |
| `string` | a vector of characters | the same; `s += c` | `s = s + c`, `substr`: O(n), they copy |
| `deque` | a vector with two open ends | also `push_front`, `pop_front`: O(1) | `insert` in the middle: O(n) |
| `unordered_map`, `unordered_set` | hash tables | `contains`, `find`, `[]`, `insert`, `erase`: O(1) on average | anything about order |
| `map`, `set` | sorted trees | all of these: O(log n), and they keep the keys sorted | |
| `stack`, `queue` | a deque with fewer doors | `push`, `pop`, `top` or `front`: O(1) | everything else is not offered |
| `priority_queue` | a heap | `top`: O(1); `push`, `pop`: O(log n) | looking at anything but the top |

`push_back` is O(1) on average over many calls: now and then the vector moves to a block of twice the size.

::: quiz
You read n numbers and must say for each whether it came before. Which container makes the whole program fast for
n = 10^6?

- [ ] a `vector`, asked with `find(v.begin(), v.end(), x)` :: `find` on a vector compares element by element. How many steps are that for n questions?
- [x] an `unordered_set`, asked with `contains(x)` :: Yes: about one step per question on average, O(n) in all.
- [ ] a `vector` that you `sort` after every new number :: Sorting costs O(n log n), and you would do it n times.
- [ ] a `queue`, because the numbers arrive in order :: A queue only shows its front. It cannot answer "is x inside?"
:::

## Counting and grouping

The insertion by `[]` is a trap when you only want to look, and a gift when you count or group: a new number starts at
0, a new vector starts empty.

```cpp run
int main() {
    vector<string> words{"red", "blue", "red", "green", "blue", "red"};
    unordered_map<string, int> count;
    for (const string& w : words) ++count[w];

    // Most frequent first; the same count in alphabetical order.
    vector<pair<string, int>> ranking(count.begin(), count.end());
    sort(ranking.begin(), ranking.end(), [](const auto& a, const auto& b) {
        if (a.second != b.second) return a.second > b.second;
        return a.first < b.first;
    });
    for (const auto& [word, n] : ranking) cout << word << " " << n << "\n";
}
```

An `unordered_map` has no order you may rely on. Sort a copy, as above, or use a `map`.

## Sorting

`sort(v.begin(), v.end())` takes O(n log n). A third argument says when `a` belongs **before** `b`. It must answer
`false` for two equal elements.

::: quiz
A learner sorts numbers from large to small like this. What is wrong?

```cpp
void sort_down(vector<int>& v) {
    sort(v.begin(), v.end(), [](int a, int b) { return a >= b; });
}
```

- [ ] Nothing, `>=` and `>` give the same order :: For numbers that all differ, yes. What does the function answer when a value meets its equal?
- [x] For two equal values it says "a before b" and also "b before a", and `sort` may then read outside the vector :: Right. The comparison must be strict: `a > b`. With `>=` this is undefined behaviour, and it often crashes only on larger inputs.
- [ ] It sorts from small to large :: The comparison says when `a` comes first: here, when it is larger.
- [ ] `sort` cannot take a function :: It can. That is the usual way to sort by a key of your own.
:::

Pairs and vectors compare their first elements, then their second ones, and so on. Often that is all you need: build
`pair<int, string>` and sort without a comparison of your own.

On a sorted vector, `lower_bound(v.begin(), v.end(), x)` finds the first element that is not less than `x` in O(log n)
steps. It returns an iterator: subtract `v.begin()` to get an index, and compare with `v.end()` before you read it.

## Heaps

::: predict
What does this program print?

```cpp
int main() {
    priority_queue<int> a;
    priority_queue<int, vector<int>, greater<int>> b;
    for (int x : {5, 1, 8}) {
        a.push(x);
        b.push(x);
    }
    cout << a.top() << " " << b.top() << "\n";
}
```

A `priority_queue` keeps the **largest** element on top. With `greater<int>` it is the smallest. Python's `heapq` is the
other way round: it always has the smallest first.
:::

`pop()` returns nothing, for all containers. Read `top()`, `front()` or `back()` first, then `pop()`. Doing either on an
empty container is undefined behaviour.

## Your turn

::: exercise lcpp05 complete
Group words by their length. One line does it, if you use what `[]` does with a missing key.
:::

::: exercise lcpp06 write
Sort by two criteria that go in opposite directions.
:::

::: explain
When would you take `map` instead of `unordered_map`, although its operations cost O(log n) instead of O(1)?
---
When the order of the keys matters: to walk through them sorted, or to find the smallest, the largest, or the next key
after a given one (`lower_bound`). A `map` also has no bad cases, while a hash table can become slow when many keys
collide, and it works for keys such as `pair` and `vector` that have no hash function in the standard library.
:::
