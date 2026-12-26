::: predict
What does this C++ program print? `show` turns a vector into text such as `[1, 2]`.

```cpp
void grow(vector<int> v) { v.push_back(3); }

int main() {
    vector<int> a{1, 2};
    grow(a);
    for (auto& x : a) x += 1;
    cout << show(a) << "\n";
}
```

`grow` gets a copy, so its `push_back` is lost. The loop works on references, so the elements change.
:::

::: quiz
`v` is an empty `vector<int>`. What happens in `for (int i = 0; i < v.size() - 1; ++i) sum += v[i];`?

- [ ] The loop does not run, because 0 < -1 is false :: `size()` has an unsigned type, which has no -1.
- [x] The loop runs and reads outside the vector :: Yes. The unsigned 0 - 1 wraps around to a huge number.
- [ ] It does not compile, because the types differ :: It compiles, at most with a warning about signed and unsigned.
- [ ] `v[i]` throws an exception :: `v.at(i)` would. `v[i]` checks nothing by itself.
:::

::: quiz
`count` is an `unordered_map<string, int>`. You want to know whether a word is in it, without changing it. What do you write?

- [ ] `if (count[word])` :: Reading with `[]` inserts a missing word with the value 0.
- [x] `if (count.contains(word))` :: Yes. `count.find(word) != count.end()` does the same in older versions.
- [ ] `if (count.top() == word)` :: `top` belongs to stacks and heaps.
- [ ] `if (find(count.begin(), count.end(), word) != count.end())` :: The elements are pairs, so this does not compile. And a search through all elements would throw away the hash table.
:::
