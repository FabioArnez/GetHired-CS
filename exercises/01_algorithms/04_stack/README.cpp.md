```cpp
bool valid_brackets(const string& s) {
    const unordered_map<char, char> match{{')', '('}, {']', '['}, {'}', '{'}};
    vector<char> stack;                  // or stack<char>, with top() and pop()
    for (char ch : s) {
        if (auto it = match.find(ch); it != match.end()) {
            if (stack.empty() || stack.back() != it->second) return false;  // closer with no matching opener on top
            stack.pop_back();
        } else {
            stack.push_back(ch);         // push indices instead of chars when you must know WHERE
        }
    }
    return stack.empty();                // leftovers were never closed
}
```

```cpp
vector<int> days_until_warmer(const vector<int>& a) {
    vector<int> ans(a.size());           // or (a.size(), -1): "no greater element"
    vector<int> stack;                   // indices still waiting; their values are non-increasing
    for (int i = 0; i < ssize(a); ++i) {
        while (!stack.empty() && a[i] > a[stack.back()]) {
            int j = stack.back();
            stack.pop_back();
            ans[j] = i - j;              // or a[i], or i: whatever the problem wants
        }
        stack.push_back(i);
    }
    return ans;
}
```
