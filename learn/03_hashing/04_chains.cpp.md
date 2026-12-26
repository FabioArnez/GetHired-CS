## In C++

The three steps are the same. The links are a `map` here, which walks its keys in sorted order, so that the output is the
same on every computer. With an `unordered_map` the code does not change and each step is O(1) on average.

```cpp run like=trace1
vector<vector<string>> teams(const map<string, string>& next_runner) {
    unordered_set<string> has_previous;  // 1. collect the successors
    for (const auto& [runner, next] : next_runner) has_previous.insert(next);

    vector<vector<string>> result;
    for (const auto& [first, next] : next_runner) {
        if (has_previous.contains(first)) continue;  // 2. skip what is not a start
        vector<string> team{first};
        string runner = first;
        while (next_runner.contains(runner)) {       // 3. walk from the start to the end
            runner = next_runner.at(runner);
            team.push_back(runner);
        }
        result.push_back(team);
    }
    return result;
}

int main() {
    cout << show(teams({{"jo", "pat"}, {"al", "jo"}, {"ed", "li"}, {"pat", "su"}})) << "\n";
}
```

Three things to know:

- `next_runner[runner]` inside the walk is dangerous. At the end of a chain it inserts the key with an empty string, and
  while you loop over an `unordered_map`, an insertion can move its buckets and make the loop's iterator invalid. A
  `const` parameter lets the compiler refuse `[]`.
- `contains` and then `at` are two lookups. `auto it = next_runner.find(runner)` needs one, and `it->second` is the next
  runner.
- No map finds a **value** quickly. `find_if` over the pairs, or a loop, is a scan of O(n) for each question, which is why
  the successors go into a set.
