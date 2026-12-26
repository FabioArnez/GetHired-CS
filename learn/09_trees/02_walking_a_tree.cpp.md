## In C++

Breadth first uses a `queue`. It has no `popleft`: `front()` reads the first item and `pop()` removes it.

```cpp run like=trace1
int main() {
    auto* root = new TreeNode(4, new TreeNode(8, new TreeNode(1), new TreeNode(6)),
                              new TreeNode(3, nullptr, new TreeNode(2)));
    vector<int> out;
    queue<TreeNode*> todo;
    todo.push(root);
    while (!todo.empty()) {
        TreeNode* node = todo.front();  // read the front, then remove it
        todo.pop();
        out.push_back(node->val);
        if (node->left) todo.push(node->left);
        if (node->right) todo.push(node->right);
    }
    cout << show(out) << "\n";
}
```

Depth first is the same recursion as in Python. The list of results is passed by reference:

```cpp
void walk(const TreeNode* node, vector<int>& out) {
    if (!node) return;
    out.push_back(node->val);  // before both calls: pre-order
    walk(node->left, out);
    walk(node->right, out);
}
```

Three things to know:

- `vector<int> out` without the `&` compiles. Every call then fills a copy of its own, and the caller's vector stays
  empty.
- For the depth, the queue holds pairs: `queue<pair<TreeNode*, int>>`. Take one out with
  `auto [node, depth] = todo.front();` and then call `pop()`. With `auto&` the two names would refer to an item that
  `pop()` has destroyed.
- `front()` and `pop()` on an empty queue are undefined behaviour. An empty tree must not enter the queue as a null
  pointer either: check `root` before the first `push`.
