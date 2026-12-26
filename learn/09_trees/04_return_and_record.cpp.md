## In C++

The two jobs stay apart in the same way. C++ has no `nonlocal`: the record is a variable of the outer function, and
the helper gets it as a reference, `int& best`.

```cpp run like=trace1
int total(const TreeNode* node, int& best) {
    if (!node) return 0;
    int left = total(node->left, best);
    int right = total(node->right, best);
    best = max(best, abs(left - right));  // record: the gap at this node
    return left + right + node->val;      // return: what the parent needs
}

int largest_gap(const TreeNode* root) {
    int best = 0;
    total(root, best);
    return best;
}

int main() {
    auto* root = new TreeNode(5, new TreeNode(10, new TreeNode(4)),
                              new TreeNode(3, nullptr, new TreeNode(9)));
    cout << largest_gap(root) << "\n";
}
```

When the parent needs two things, return a small struct. Its fields have names, which `first` and `second` do not:

```cpp
struct Scan { int sum, nodes; };

Scan scan(const TreeNode* node) {
    if (!node) return {0, 0};
    auto [left_sum, left_nodes] = scan(node->left);
    auto [right_sum, right_nodes] = scan(node->right);
    return {left_sum + right_sum + node->val, left_nodes + right_nodes + 1};
}
```

Three things to know:

- `int best` without the `&` compiles. Every call then changes a copy, and the answer stays 0.
- A lambda cannot simply call itself. `auto total = [&](this auto self, ..)` needs C++23. A `function<int(TreeNode*)>`
  that captures itself by reference works, but every call goes through an extra pointer. A second function is the
  simple way.
- An average is a division: `sum / nodes` with two `int` values cuts the fraction off. Write `double(sum) / nodes`.
