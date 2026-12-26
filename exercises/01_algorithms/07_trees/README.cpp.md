```cpp part
struct TreeNode {                       // given, like LeetCode's
    int val;
    TreeNode* left;
    TreeNode* right;
    TreeNode(int val = 0, TreeNode* left = nullptr, TreeNode* right = nullptr) : val(val), left(left), right(right) {}
};
```

```cpp part
int solve(TreeNode* node) {
    if (!node) return BASE;             // what an empty subtree contributes (0, true, nullptr, ...)
    auto left = solve(node->left);      // trust the recursion: assume it is correct for subtrees
    auto right = solve(node->right);
    return combine(node->val, left, right);
}
```

```cpp
int diameter(TreeNode* root) {
    int best = 0;
    auto height = [&](auto& self, TreeNode* node) -> int {  // returns: nodes on the longest downward path
        if (!node) return 0;            // [&] lets the lambda change best; it receives itself to recurse
        int l = self(self, node->left), r = self(self, node->right);
        best = max(best, l + r);        // the path that bends here
        return 1 + max(l, r);           // only one arm can continue upwards
    };
    height(height, root);
    return best;
}
```

```cpp
bool ok(TreeNode* node, long long low, long long high) {  // every value in this subtree must lie in (low, high)
    if (!node) return true;
    if (node->val <= low || node->val >= high) return false;
    return ok(node->left, low, node->val) && ok(node->right, node->val, high);
}


bool valid_bst(TreeNode* root) {        // alg42; long long, because a value may be INT_MIN or INT_MAX
    return ok(root, LLONG_MIN, LLONG_MAX);
}
```

```cpp
vector<vector<int>> level_order(TreeNode* root) {
    vector<vector<int>> out;
    queue<TreeNode*> todo;
    if (root) todo.push(root);
    while (!todo.empty()) {
        vector<int> level;
        for (int n = todo.size(); n > 0; --n) {  // size() read ONCE: exactly the nodes of this level
            TreeNode* node = todo.front();       // front() looks, pop() removes and returns nothing
            todo.pop();
            level.push_back(node->val);
            if (node->left) todo.push(node->left);
            if (node->right) todo.push(node->right);
        }
        out.push_back(level);
    }
    return out;
}
```

```cpp
vector<int> inorder(TreeNode* root) {
    vector<int> out;
    vector<TreeNode*> stack;
    TreeNode* node = root;
    while (node || !stack.empty()) {
        while (node) {                  // run down the left spine
            stack.push_back(node);
            node = node->left;
        }
        node = stack.back();            // next value in sorted order
        stack.pop_back();
        out.push_back(node->val);
        node = node->right;
    }
    return out;
}
```
