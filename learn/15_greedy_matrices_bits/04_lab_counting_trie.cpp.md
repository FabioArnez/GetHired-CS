## In C++

`Node` is a `struct` with three fields, and it is given. `CountingTrie` is a `class`: the root and the number of nodes
are private, the seven methods are public. The root is an ordinary member, `Node root;`, so it exists as soon as the
trie does.

**Who owns the memory.** A node owns its children: the map holds a `unique_ptr<Node>` for each of them. When a child
is erased from the map, the child and everything below it are freed. When the trie goes, all nodes go. You write no
`delete` and no destructor. To walk, use a plain `Node*` or `const Node*`: it looks at a node and owns nothing.
`child.get()` gives you that pointer.

The number of nodes, counted without a trie:

```cpp run
int main() {
    vector<string> words = {"car", "card", "care", "cat", "do"};
    set<string> prefixes;
    size_t letters = 0;
    for (const string& word : words) {
        letters += word.size();
        for (size_t end = 1; end <= word.size(); ++end) prefixes.insert(word.substr(0, end));
    }
    cout << prefixes.size() + 1 << " " << letters << "\n";
}
```

**What the library offers.** There is no trie. The nearest tool is a sorted `set<string>` or `map<string, int>`, where
the words with one prefix stand next to each other:

```cpp
set<string> words = {"car", "card", "care", "cat", "do"};
for (auto it = words.lower_bound("car"); it != words.end() && it->starts_with("car"); ++it)
    cout << *it << " ";  // car card care
```

Four things to know:

- `children[ch]` inserts an empty entry when the letter is missing. That is useful in `add`, and wrong in every method
  that only asks. Use `find` or `contains` there, and mark those methods `const`: then the compiler refuses
  `children[ch]`.
- After you erase a child, every pointer to it or to a node below it is invalid. Do not read `passes` from it
  afterwards.
- `add("")` throws `invalid_argument`. Throw before the first change, so that a refused word leaves the trie as it was.
- A class with a `unique_ptr` inside can be moved, not copied. `CountingTrie b = a;` does not compile.
