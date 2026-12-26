The C++ versions of the templates in algorithms.md: one block for each Python block, in the same order. The page and
`gym.py cheat` show them in place of the Python ones to those who work in C++. `ListNode` and `TreeNode` are given.

## Imports

```cpp
#include <algorithm>
#include <climits>
#include <functional>
#include <numeric>
#include <optional>
#include <queue>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
```

## Hashing

```cpp
vector<int> two_sum(const vector<int>& nums, int target) {
    unordered_map<int, int> seen;              // value -> index of an EARLIER element
    for (int i = 0; i < ssize(nums); ++i) {
        auto it = seen.find(target - nums[i]); // find, not []: [] would insert the missing key
        if (it != seen.end()) return {it->second, i};
        seen[nums[i]] = i;                     // store after checking, so x does not pair with itself
    }
    return {};
}


int count_subarrays_with_sum(const vector<int>& nums, int k) {
    unordered_map<long long, int> seen{{0, 1}};  // the empty prefix
    long long prefix = 0;
    int count = 0;
    for (int x : nums) {
        prefix += x;
        if (auto it = seen.find(prefix - k); it != seen.end()) count += it->second;
        ++seen[prefix];
    }
    return count;
}


vector<vector<string>> group_anagrams(const vector<string>& words) {
    unordered_map<string, vector<string>> groups;
    for (const string& w : words) {
        string key = w;                        // canonical key: the sorted letters
        sort(key.begin(), key.end());
        groups[key].push_back(w);
    }
    vector<vector<string>> out;
    for (auto& [key, group] : groups) out.push_back(std::move(group));
    return out;                                // in no particular order
}
```

## Two pointers

```cpp
optional<pair<int, int>> pair_with_sum(const vector<int>& a, int target) {  // a is sorted
    int lo = 0, hi = ssize(a) - 1;             // ssize is signed: size() - 1 of an empty vector is huge
    while (lo < hi) {
        int s = a[lo] + a[hi];
        if (s == target) return pair{lo, hi};
        if (s < target) ++lo;                  // need a bigger sum
        else --hi;
    }
    return nullopt;
}


int dedupe_sorted_in_place(vector<int>& a) {
    int w = 0;                                 // a[0..w) is the answer so far
    for (int x : a)
        if (w == 0 || x != a[w - 1]) a[w++] = x;
    return w;                                  // a.resize(w) would drop the rest
}
```

## Sliding window

```cpp
int longest_without_repeats(const string& s) {  // variable window: grow right, shrink while INVALID
    vector<int> count(256);
    int best = 0, left = 0;
    for (int right = 0; right < ssize(s); ++right) {
        unsigned char ch = s[right];           // a plain char may be negative
        ++count[ch];
        while (count[ch] > 1) --count[(unsigned char)s[left++]];
        best = max(best, right - left + 1);    // window is valid here
    }
    return best;
}


int shortest_with_sum_at_least(const vector<int>& a, int target) {  // positives only
    int best = INT_MAX, left = 0;
    long long total = 0;
    for (int right = 0; right < ssize(a); ++right) {
        total += a[right];
        while (total >= target) {              // shrink while VALID, recording before each shrink
            best = min(best, right - left + 1);
            total -= a[left++];
        }
    }
    return best == INT_MAX ? 0 : best;
}


int max_sum_of_size_k(const vector<int>& a, int k) {  // fixed window
    int window = accumulate(a.begin(), a.begin() + k, 0), best = window;
    for (int i = k; i < ssize(a); ++i) {
        window += a[i] - a[i - k];
        best = max(best, window);
    }
    return best;
}


vector<int> window_maxima(const vector<int>& a, int k) {  // monotonic deque of indices, values decreasing
    deque<int> dq;
    vector<int> out;
    for (int i = 0; i < ssize(a); ++i) {
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);
        if (dq.front() <= i - k) dq.pop_front();  // front fell out of the window
        if (i >= k - 1) out.push_back(a[dq.front()]);
    }
    return out;
}
```

## Stack

```cpp
bool valid_brackets(const string& s) {
    const unordered_map<char, char> match{{')', '('}, {']', '['}, {'}', '{'}};
    vector<char> stack;
    for (char ch : s) {
        auto it = match.find(ch);
        if (it == match.end()) {
            stack.push_back(ch);
        } else {
            if (stack.empty() || stack.back() != it->second) return false;
            stack.pop_back();                  // pop_back returns nothing: read back() first
        }
    }
    return stack.empty();
}


vector<int> days_until_warmer(const vector<int>& temps) {  // "next greater element"
    vector<int> res(temps.size()), stack;      // stack: indices still waiting; their temps are decreasing
    for (int i = 0; i < ssize(temps); ++i) {
        while (!stack.empty() && temps[stack.back()] < temps[i]) {
            res[stack.back()] = i - stack.back();  // store temps[i] instead for "next greater value"
            stack.pop_back();
        }
        stack.push_back(i);
    }
    return res;
}
```

## Binary search

```cpp
int first_true(int lo, int hi, const function<bool(int)>& ok) {
    // Smallest x in [lo, hi) with ok(x) true, or hi if none. ok must be false...false true...true.
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;          // lo + hi could overflow
        if (ok(mid)) hi = mid;                 // mid might be the answer: keep it
        else lo = mid + 1;
    }
    return lo;
}


int lower_bound_index(const vector<int>& a, int x) {  // same as lower_bound(a.begin(), a.end(), x) - a.begin()
    return first_true(0, a.size(), [&](int i) { return a[i] >= x; });
}


int min_eating_speed(const vector<int>& piles, int h) {  // binary search on the ANSWER (alg29)
    return first_true(1, *max_element(piles.begin(), piles.end()) + 1, [&](int k) {
        long long hours = 0;                   // the sum may not fit in an int
        for (int p : piles) hours += (p + k - 1LL) / k;
        return hours <= h;
    });
}


int index_of(const vector<int>& a, int x) {    // exact match, closed interval
    int lo = 0, hi = ssize(a) - 1;             // hi must be signed: it may become -1
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] == x) return mid;
        if (a[mid] < x) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}
```

## Linked lists

```cpp
ListNode* reverse_list(ListNode* head) {
    ListNode* prev = nullptr;
    while (head) {
        ListNode* nxt = head->next;            // save before overwriting
        head->next = prev;
        prev = head;
        head = nxt;
    }
    return prev;
}


ListNode* middle(ListNode* head) {             // second middle for even lengths
    ListNode *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}


bool has_cycle(ListNode* head) {
    ListNode *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return true;         // pointers: the same node, not the same value
    }
    return false;
}


ListNode* merge_sorted(ListNode* a, ListNode* b) {
    ListNode dummy, *tail = &dummy;            // a dummy head removes the "empty result" special case
    while (a && b) {
        ListNode*& smaller = a->val <= b->val ? a : b;  // a reference: moving it moves a or b
        tail->next = smaller;
        tail = smaller;
        smaller = smaller->next;
    }
    tail->next = a ? a : b;
    return dummy.next;
}


ListNode* remove_nth_from_end(ListNode* head, int n) {
    ListNode dummy(0, head), *lead = &dummy, *trail = &dummy;
    for (int i = 0; i <= n; ++i) lead = lead->next;  // gap of n nodes between trail and lead
    while (lead) {
        lead = lead->next;
        trail = trail->next;
    }
    trail->next = trail->next->next;           // the removed node is not freed; say so in an interview
    return dummy.next;
}
```

## Trees

```cpp
int height(TreeNode* node) {                   // post-order: children first, then combine
    return node ? 1 + max(height(node->left), height(node->right)) : 0;
}


vector<vector<int>> levels(TreeNode* root) {   // BFS by level
    vector<vector<int>> out;
    queue<TreeNode*> q;
    if (root) q.push(root);
    while (!q.empty()) {
        vector<int> level;
        for (int n = q.size(); n > 0; --n) {   // exactly the nodes of this level: size() is read ONCE
            TreeNode* node = q.front();
            q.pop();
            level.push_back(node->val);
            if (node->left) q.push(node->left);
            if (node->right) q.push(node->right);
        }
        out.push_back(level);
    }
    return out;
}


bool is_bst(TreeNode* node, long long lo = LLONG_MIN, long long hi = LLONG_MAX) {  // pre-order: pass bounds down
    if (!node) return true;
    if (node->val <= lo || node->val >= hi) return false;  // long long: a value may be INT_MIN or INT_MAX
    return is_bst(node->left, lo, node->val) && is_bst(node->right, node->val, hi);
}


vector<int> inorder(TreeNode* root) {          // iterative; sorted order for a BST (k-th smallest: stop at k)
    vector<int> out;
    vector<TreeNode*> stack;
    TreeNode* node = root;
    while (node || !stack.empty()) {
        for (; node; node = node->left) stack.push_back(node);
        node = stack.back();
        stack.pop_back();
        out.push_back(node->val);
        node = node->right;
    }
    return out;
}


TreeNode* lowest_common_ancestor(TreeNode* root, TreeNode* p, TreeNode* q) {  // p and q are nodes of this tree
    if (!root || root == p || root == q) return root;
    TreeNode* left = lowest_common_ancestor(root->left, p, q);
    TreeNode* right = lowest_common_ancestor(root->right, p, q);
    if (left && right) return root;
    return left ? left : right;
}
```

## Heaps

```cpp
vector<int> k_largest(const vector<int>& nums, int k) {  // O(n log k): min-heap of the k best so far
    priority_queue<int, vector<int>, greater<>> h;  // priority_queue is a MAX-heap unless you say greater<>
    for (int x : nums) {
        h.push(x);
        if (ssize(h) > k) h.pop();             // drop the smallest; h.top() is the k-th largest
    }
    vector<int> out;
    for (; !h.empty(); h.pop()) out.push_back(h.top());
    reverse(out.begin(), out.end());
    return out;
}


vector<int> merge_k_sorted(const vector<vector<int>>& lists) {
    priority_queue<tuple<int, int, int>, vector<tuple<int, int, int>>, greater<>> h;  // (value, list id, position)
    for (int i = 0; i < ssize(lists); ++i)
        if (!lists[i].empty()) h.push({lists[i][0], i, 0});
    vector<int> out;
    while (!h.empty()) {
        auto [x, i, j] = h.top();
        h.pop();
        out.push_back(x);
        if (j + 1 < ssize(lists[i])) h.push({lists[i][j + 1], i, j + 1});
    }
    return out;
}


class RunningMedian {                          // two heaps around the middle
    priority_queue<int> lo;                            // max-heap: the smaller half
    priority_queue<int, vector<int>, greater<>> hi;    // min-heap: the larger half

public:
    void add(int x) {
        lo.push(x);
        hi.push(lo.top());                     // largest of lo moves to hi
        lo.pop();
        if (hi.size() > lo.size()) {           // rebalance: size(lo) >= size(hi)
            lo.push(hi.top());
            hi.pop();
        }
    }
    double median() { return lo.size() > hi.size() ? lo.top() : (lo.top() + hi.top()) / 2.0; }
};
```

## Intervals

```cpp
vector<vector<int>> merge_intervals(vector<vector<int>> intervals) {  // by value: the caller's list stays as it is
    sort(intervals.begin(), intervals.end());
    vector<vector<int>> out;
    for (const auto& iv : intervals) {
        if (!out.empty() && iv[0] <= out.back()[1])  // overlaps (touching counts; use < if it should not)
            out.back()[1] = max(out.back()[1], iv[1]);
        else
            out.push_back(iv);
    }
    return out;
}


int rooms_needed(const vector<vector<int>>& intervals) {  // half-open [start, end)
    vector<pair<int, int>> events;
    for (const auto& iv : intervals) {
        events.push_back({iv[0], 1});
        events.push_back({iv[1], -1});
    }
    sort(events.begin(), events.end());        // at equal times, -1 sorts first: an end frees the room
    int current = 0, best = 0;
    for (auto [time, delta] : events) {
        current += delta;
        best = max(best, current);
    }
    return best;
}


vector<vector<int>> intersections(const vector<vector<int>>& a, const vector<vector<int>>& b) {  // two sorted lists
    vector<vector<int>> out;
    for (size_t i = 0, j = 0; i < a.size() && j < b.size();) {
        int lo = max(a[i][0], b[j][0]), hi = min(a[i][1], b[j][1]);
        if (lo <= hi) out.push_back({lo, hi});
        if (a[i][1] < b[j][1]) ++i;            // advance the one that ends first
        else ++j;
    }
    return out;
}
```

## Graphs

```cpp
vector<vector<int>> adjacency(int n, const vector<pair<int, int>>& edges, bool directed = false) {  // nodes 0..n-1
    vector<vector<int>> adj(n);
    for (auto [u, v] : edges) {
        adj[u].push_back(v);
        if (!directed) adj[v].push_back(u);
    }
    return adj;
}


vector<int> bfs_distances(const vector<vector<int>>& adj, const vector<int>& sources) {
    // unweighted shortest paths; several sources = multi-source BFS; -1: not reached
    vector<int> dist(adj.size(), -1);
    queue<int> q;
    for (int s : sources) {
        dist[s] = 0;
        q.push(s);
    }
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (dist[v] != -1) continue;       // mark when PUSHING, or nodes get queued many times
            dist[v] = dist[u] + 1;
            q.push(v);
        }
    }
    return dist;
}


int count_islands(vector<vector<char>> grid) {  // by value: the copy serves as the visited set
    int R = grid.size(), C = grid[0].size(), count = 0;
    for (int r = 0; r < R; ++r)
        for (int c = 0; c < C; ++c) {
            if (grid[r][c] != '1') continue;
            ++count;
            grid[r][c] = '0';
            vector<pair<int, int>> stack{{r, c}};  // iterative DFS: a deep recursion overflows the stack
            while (!stack.empty()) {
                auto [i, j] = stack.back();
                stack.pop_back();
                for (auto [ni, nj] : {pair{i + 1, j}, {i - 1, j}, {i, j + 1}, {i, j - 1}})
                    if (0 <= ni && ni < R && 0 <= nj && nj < C && grid[ni][nj] == '1') {
                        grid[ni][nj] = '0';
                        stack.push_back({ni, nj});
                    }
            }
        }
    return count;
}


vector<int> topo_order(int n, const vector<pair<int, int>>& edges) {  // Kahn; edge (u, v) = u before v
    vector<vector<int>> adj(n);
    vector<int> indeg(n), order;
    for (auto [u, v] : edges) {
        adj[u].push_back(v);
        ++indeg[v];
    }
    for (int i = 0; i < n; ++i)
        if (indeg[i] == 0) order.push_back(i);
    for (size_t k = 0; k < order.size(); ++k)  // the order itself is the queue: k is its front
        for (int v : adj[order[k]])
            if (--indeg[v] == 0) order.push_back(v);
    if (ssize(order) < n) order.clear();       // shorter means a cycle
    return order;
}


vector<long long> dijkstra(const vector<vector<pair<int, int>>>& adj, int src) {  // adj[u]: (v, weight >= 0)
    vector<long long> dist(adj.size(), LLONG_MAX);  // LLONG_MAX: not reached; never add to it
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> h;
    dist[src] = 0;
    h.push({0, src});
    while (!h.empty()) {
        auto [d, u] = h.top();
        h.pop();
        if (d > dist[u]) continue;             // stale entry: u was already settled with a shorter d
        for (auto [v, w] : adj[u])
            if (d + w < dist[v]) {
                dist[v] = d + w;
                h.push({dist[v], v});
            }
    }
    return dist;
}


struct DSU {                                   // union-find with path halving and union by size
    vector<int> parent, size;
    int components;

    DSU(int n) : parent(n), size(n, 1), components(n) { iota(parent.begin(), parent.end(), 0); }

    int find(int x) {
        while (parent[x] != x) x = parent[x] = parent[parent[x]];
        return x;
    }

    bool join(int a, int b) {                  // union is a keyword; false if already connected
        a = find(a), b = find(b);
        if (a == b) return false;
        if (size[a] < size[b]) swap(a, b);
        parent[b] = a;
        size[a] += size[b];
        --components;
        return true;
    }
};
```

## Backtracking

```cpp
vector<vector<int>> subsets(const vector<int>& nums) {
    vector<vector<int>> out;
    vector<int> path;
    auto bt = [&](auto& self, int i) -> void {  // a lambda that calls itself receives itself
        if (i == ssize(nums)) {
            out.push_back(path);               // push_back copies the path
            return;
        }
        path.push_back(nums[i]);               // take nums[i]
        self(self, i + 1);
        path.pop_back();                       // undo
        self(self, i + 1);                     // skip nums[i]
    };
    bt(bt, 0);
    return out;
}


vector<vector<int>> permutations(const vector<int>& nums) {
    vector<vector<int>> out;
    vector<int> path;
    vector<char> used(nums.size());
    auto bt = [&](auto& self) -> void {
        if (path.size() == nums.size()) {
            out.push_back(path);
            return;
        }
        for (int i = 0; i < ssize(nums); ++i) {
            if (used[i]) continue;
            used[i] = true;
            path.push_back(nums[i]);
            self(self);
            path.pop_back();
            used[i] = false;
        }
    };
    bt(bt);
    return out;
}


vector<vector<int>> combination_sum(vector<int> cands, int target) {
    vector<vector<int>> out;
    vector<int> path;
    sort(cands.begin(), cands.end());
    auto bt = [&](auto& self, int start, int remaining) -> void {
        if (remaining == 0) {
            out.push_back(path);
            return;
        }
        for (int i = start; i < ssize(cands); ++i) {  // start index: each combination once, in one order
            if (cands[i] > remaining) break;   // sorted, so every later candidate is too big
            path.push_back(cands[i]);
            self(self, i, remaining - cands[i]);  // i: reuse allowed; i + 1: each item at most once
            path.pop_back();
        }
    };
    bt(bt, 0, target);
    return out;
}
```

## Dynamic programming

```cpp
long long climb(int n) {                       // top-down: plain recursion + a table of known answers
    vector<long long> memo(n + 1, -1);         // -1: not known yet
    auto ways = [&](auto& self, int i) -> long long {
        if (i <= 1) return 1;
        if (memo[i] == -1) memo[i] = self(self, i - 1) + self(self, i - 2);
        return memo[i];
    };
    return ways(ways, n);
}


int rob(const vector<int>& nums) {             // 1-D with two rolling variables
    int best = 0, prev = 0;                    // best without the last element / without the last two
    for (int x : nums) prev = exchange(best, max(best, prev + x));  // skip x, or take x on top of prev
    return best;
}


int lcs(const string& a, const string& b) {    // 2-D with a sentinel row and column of zeros
    vector<vector<int>> dp(a.size() + 1, vector<int>(b.size() + 1));
    for (size_t i = 1; i <= a.size(); ++i)
        for (size_t j = 1; j <= b.size(); ++j)
            dp[i][j] = a[i - 1] == b[j - 1] ? dp[i - 1][j - 1] + 1 : max(dp[i - 1][j], dp[i][j - 1]);
    return dp[a.size()][b.size()];
}


int edit_distance(const string& a, const string& b) {
    int m = a.size(), n = b.size();
    vector<vector<int>> dp(m + 1, vector<int>(n + 1));
    for (int i = 0; i <= m; ++i) dp[i][0] = i;  // delete everything
    for (int j = 0; j <= n; ++j) dp[0][j] = j;  // insert everything
    for (int i = 1; i <= m; ++i)
        for (int j = 1; j <= n; ++j)
            if (a[i - 1] == b[j - 1]) dp[i][j] = dp[i - 1][j - 1];
            else dp[i][j] = 1 + min({dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]});  // delete, insert, replace
    return dp[m][n];
}


int knapsack_01(const vector<int>& weights, const vector<int>& values, int capacity) {
    vector<int> dp(capacity + 1);
    for (size_t i = 0; i < weights.size(); ++i)
        for (int c = capacity; c >= weights[i]; --c)  // BACKWARDS: each item used at most once
            dp[c] = max(dp[c], dp[c - weights[i]] + values[i]);
    return dp[capacity];
}


int min_coins(const vector<int>& coins, int amount) {  // unbounded: forwards
    const int NONE = amount + 1;               // more than any answer, and NONE + 1 does not overflow
    vector<int> dp(amount + 1, NONE);
    dp[0] = 0;
    for (int c = 1; c <= amount; ++c)
        for (int coin : coins)
            if (coin <= c) dp[c] = min(dp[c], dp[c - coin] + 1);
    return dp[amount] == NONE ? -1 : dp[amount];
}


long long count_coin_combinations(const vector<int>& coins, int amount) {
    vector<long long> dp(amount + 1);
    dp[0] = 1;
    for (int coin : coins)                     // coins OUTER: combinations; amounts outer: ordered sequences
        for (int c = coin; c <= amount; ++c) dp[c] += dp[c - coin];
    return dp[amount];
}


int lis_length(const vector<int>& nums) {      // O(n log n) patience sorting
    vector<int> tails;                         // tails[k] = smallest tail of an increasing run of length k + 1
    for (int x : nums) {
        auto it = lower_bound(tails.begin(), tails.end(), x);  // upper_bound for non-decreasing runs
        if (it == tails.end()) tails.push_back(x);
        else *it = x;
    }
    return tails.size();
}


bool word_break(const string& s, const vector<string>& words) {
    unordered_set<string> vocab(words.begin(), words.end());
    vector<char> ok(s.size() + 1);             // ok[i]: the first i characters can be segmented
    ok[0] = true;
    for (size_t i = 1; i <= s.size(); ++i)
        for (size_t j = 0; j < i && !ok[i]; ++j)
            ok[i] = ok[j] && vocab.contains(s.substr(j, i - j));  // substr takes (start, LENGTH)
    return ok[s.size()];
}


int count_palindromic_substrings(const string& s) {  // expand around the 2n - 1 centres: O(n^2) time, O(1) space
    int n = s.size(), count = 0;
    for (int centre = 0; centre < 2 * n - 1; ++centre)  // odd-length centre: lo == hi; even-length: hi == lo + 1
        for (int lo = centre / 2, hi = (centre + 1) / 2; lo >= 0 && hi < n && s[lo] == s[hi]; --lo, ++hi)
            ++count;                           // s[lo..hi] is a palindrome; track the longest here too
    return count;
}
```

## Greedy, trie, matrix, bits

```cpp
int max_subarray(const vector<int>& nums) {    // Kadane
    int best = nums[0], cur = nums[0];
    for (size_t i = 1; i < nums.size(); ++i) {
        cur = max(nums[i], cur + nums[i]);     // extend, or start again at nums[i]
        best = max(best, cur);
    }
    return best;
}


bool can_jump(const vector<int>& nums) {       // greedy: furthest reachable index
    int reach = 0;
    for (int i = 0; i < ssize(nums); ++i) {
        if (i > reach) return false;
        reach = max(reach, i + nums[i]);
    }
    return true;
}


class Trie {
    struct Node {
        unordered_map<char, unique_ptr<Node>> children;  // unique_ptr: the trie frees its nodes by itself
        bool is_word = false;
    };
    Node root;

    Node* walk(const string& s) {
        Node* node = &root;
        for (char ch : s) {
            auto it = node->children.find(ch);
            if (it == node->children.end()) return nullptr;
            node = it->second.get();
        }
        return node;
    }

public:
    void insert(const string& word) {
        Node* node = &root;
        for (char ch : word) {
            auto& child = node->children[ch];
            if (!child) child = make_unique<Node>();
            node = child.get();
        }
        node->is_word = true;
    }
    bool search(const string& word) {
        Node* node = walk(word);
        return node && node->is_word;
    }
    bool starts_with(const string& prefix) { return walk(prefix) != nullptr; }
};


void rotate_in_place(vector<vector<int>>& m) {  // 90 degrees clockwise = transpose, then reverse each row
    int n = m.size();
    for (int i = 0; i < n; ++i)
        for (int j = i + 1; j < n; ++j) swap(m[i][j], m[j][i]);
    for (auto& row : m) reverse(row.begin(), row.end());
}


vector<int> spiral(const vector<vector<int>>& m) {
    vector<int> out;
    int top = 0, bottom = ssize(m) - 1, left = 0, right = ssize(m[0]) - 1;
    while (top <= bottom && left <= right) {
        for (int c = left; c <= right; ++c) out.push_back(m[top][c]);
        ++top;
        for (int r = top; r <= bottom; ++r) out.push_back(m[r][right]);
        --right;
        if (top <= bottom) {
            for (int c = right; c >= left; --c) out.push_back(m[bottom][c]);
            --bottom;
        }
        if (left <= right) {
            for (int r = bottom; r >= top; --r) out.push_back(m[r][left]);
            ++left;
        }
    }
    return out;
}


vector<int> count_bits(int n) {                // popcount of 0..n in O(n); popcount(unsigned) does one number
    vector<int> bits(n + 1);
    for (int i = 1; i <= n; ++i) bits[i] = bits[i >> 1] + (i & 1);
    return bits;
}
```
