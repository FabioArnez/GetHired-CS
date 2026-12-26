```cpp
int max_subarray(const vector<int>& nums) {
    int best = nums[0], cur = nums[0];    // initialize from the data, not from 0, when values can be negative
    for (size_t i = 1; i < nums.size(); ++i) {
        cur = max(nums[i], cur + nums[i]);  // update the summary of "everything up to here"
        best = max(best, cur);              // and the answer
    }
    return best;
}
```

```cpp
struct Node {
    unordered_map<char, Node*> children;  // or array<Node*, 26> for lowercase letters: faster, always 26 slots
    bool is_word = false;
};


Node* walk(Node* root, const string& s) {  // the node for prefix s, or nullptr
    Node* node = root;
    for (char ch : s) {
        auto it = node->children.find(ch);  // not node->children[ch]: that would add the key
        if (it == node->children.end()) return nullptr;
        node = it->second;
    }
    return node;
}
```
