## In C++

The three steps are the same. A link is a pointer, `TreeNode*`, and the empty tree is `nullptr`.

```cpp run like=trace1
int total(const TreeNode* node) {
    if (node == nullptr) return 0;         // 1. the empty tree
    int left = total(node->left);          // 2. ask both subtrees
    int right = total(node->right);
    return left + right + node->val;       // 3. combine with the node itself
}

int main() {
    auto* root = new TreeNode(6, new TreeNode(3, new TreeNode(8), new TreeNode(1)),
                              new TreeNode(4));
    cout << total(root) << "\n";
}
```

A yes-or-no answer stops early here too: `&&` does not evaluate its right side when the left side is false. So the null
check goes first:

```cpp
bool all_positive(const TreeNode* node) {
    return node == nullptr ||
           (node->val > 0 && all_positive(node->left) && all_positive(node->right));
}
```

Three things to know:

- `node->val` on a null pointer is undefined behaviour, not an error that you can catch. Often the program crashes,
  but the compiler may also assume that it never happens and remove a null check that comes later.
- There is no limit of 1000 calls, and no exception when the stack is full. On the main thread the stack often has 8
  MB, enough for about 100 000 simple calls. A path of 10^6 nodes ends the program without a message.
- `TreeNode` holds plain pointers and nobody frees the nodes. Interview sites do the same. In your own code, let each
  node own its children with `unique_ptr<TreeNode> left, right;`, and pass `const TreeNode*` to functions that only
  read.
