```cpp part
vector<vector<int>> solve(const vector<int>& items) {
    vector<vector<int>> out;
    vector<int> path;                 // the partial solution, shared by the whole recursion

    auto backtrack = [&](auto& self, State state) -> void {
        if (is_complete(path)) {      // a leaf (or, for subsets, every node)
            out.push_back(path);      // push_back COPIES path, which keeps changing after this line
            return;
        }
        for (int choice : candidates(state)) {
            if (!is_valid(choice)) continue;  // prune: skip choices that cannot lead to a solution
            path.push_back(choice);   // 1. choose
            self(self, next_state);   // 2. explore
            path.pop_back();          // 3. un-choose: restore exactly what step 1 changed
        }
    };
    backtrack(backtrack, initial_state);
    return out;
}
```
