```cpp
// 1. Seen-set: stop at the first repeat
bool has_repeat(const vector<int>& nums) {
    unordered_set<int> seen;
    for (int x : nums)
        if (!seen.insert(x).second) return true;  // insert also says whether x was new
    return false;
}


// 2. Complement map: "does an earlier element complete this one?"   (alg01)
vector<int> two_sum(const vector<int>& nums, int target) {
    unordered_map<int, int> index_of;
    for (int j = 0; j < ssize(nums); ++j) {
        auto it = index_of.find(target - nums[j]);  // look up BEFORE inserting: never pair x with itself
        if (it != index_of.end()) return {it->second, j};
        index_of[nums[j]] = j;
    }
    return {};
}


// 3. Counting
unordered_map<int, int> count_values(const vector<int>& nums) {
    unordered_map<int, int> counts;
    for (int x : nums) ++counts[x];            // [] starts a missing key at 0; letters: array<int, 26>, ch - 'a'
    return counts;
}


// 4. Group by a canonical key                                        (alg04)
vector<vector<string>> group_anagrams(const vector<string>& words) {
    unordered_map<string, vector<string>> groups;
    for (const string& w : words) {
        string key = w;
        sort(key.begin(), key.end());          // sorts in place, so work on a copy
        groups[key].push_back(w);              // a vector or pair as key needs map, or a hash of your own
    }
    vector<vector<string>> out;
    for (auto& [key, group] : groups) out.push_back(group);
    return out;
}


// 5. Prefix sums + counts of earlier prefixes                        (alg08)
int count_subarrays_with_sum(const vector<int>& nums, int k) {
    unordered_map<long long, int> seen{{0, 1}};  // the empty prefix
    long long total = 0;
    int count = 0;
    for (int x : nums) {
        total += x;
        if (seen.contains(total - k)) count += seen[total - k];  // earlier prefixes P with total - P == k
        ++seen[total];
    }
    return count;
}


// 6. Bucket by count (counts are integers in 1..n)                   (alg05)
vector<vector<int>> values_by_count(const vector<int>& nums) {
    vector<vector<int>> buckets(nums.size() + 1);
    for (auto [value, c] : count_values(nums)) buckets[c].push_back(value);
    return buckets;
}
```
