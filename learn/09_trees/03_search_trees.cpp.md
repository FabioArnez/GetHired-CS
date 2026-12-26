## In C++

Search and insert follow one path down, as in Python. A pointer to a link, `TreeNode**`, makes the insert short: it
stands on the link itself, so no `parent` is needed and the empty tree is no special case.

```cpp run like=predict2
void insert(TreeNode*& root, int x) {
    TreeNode** link = &root;
    while (*link != nullptr)  // 1. walk down as in a search
        link = x < (*link)->val ? &(*link)->left : &(*link)->right;
    *link = new TreeNode(x);  // 2. attach the new node where the walk fell off
}

void in_order(const TreeNode* node, vector<int>& out) {
    if (!node) return;
    in_order(node->left, out);
    out.push_back(node->val);
    in_order(node->right, out);
}

int main() {
    TreeNode* root = nullptr;
    for (int x : {8, 3, 10, 1, 6, 4, 14}) insert(root, x);
    vector<int> out;
    in_order(root, out);
    cout << show(out) << "\n";
}
```

The library has balanced search trees: `set` and `map`. They keep the keys sorted, and every step costs O(log n).

```cpp
map<int, string> shelf = {{10, "c"}, {3, "a"}, {8, "b"}};
auto it = shelf.lower_bound(4);              // the first key that is not less than 4: here 8
bool found = it != shelf.end();              // end() means that there is no such key
int below = it != shelf.begin() ? prev(it)->first : -1;  // the key before it: here 3
```

Three things to know:

- `set` and `map` are the search trees, `unordered_set` and `unordered_map` are the hash tables. Python's `dict` is
  the second kind. Only the first kind can answer "the next larger key".
- `lower_bound` gives the first key `>= x`, `upper_bound` the first key `> x`. Call them on the `set`: the free
  function `lower_bound(s.begin(), s.end(), x)` needs O(n) steps there.
- Do not read `*it` before the check against `end()`. Reading at `end()` is undefined behaviour.
