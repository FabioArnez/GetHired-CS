// lgraph07 · Tasks That Can Start Now
#include "gym.hpp"

vector<string> can_start(const unordered_map<string, vector<string>>& adj, const unordered_set<string>& finished) {
    unordered_map<string, int> waiting;  // 1. count, for every task, the unfinished tasks it waits for
    for (const auto& [t, later] : adj) waiting[t] = 0;
    for (const auto& [t, later] : adj) {
        for (const string& nxt : later) {
            // the arrow t -> nxt holds nxt back only while t is not finished: count it only then.
            // >>> SOLUTION
            if (!finished.contains(t)) ++waiting[nxt];
            // <<< SOLUTION
        }
    }
    vector<string> ready;
    for (const auto& [t, later] : adj) {  // 2. collect what waits for nothing
        // a task can start if it waits for nothing and is not finished itself.
        // >>> SOLUTION
        if (waiting[t] == 0 && !finished.contains(t)) ready.push_back(t);
        // <<< SOLUTION
    }
    ranges::sort(ready);
    return ready;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) for the count, plus O(V log V) for sorting the answer.
// * ++waiting[nxt] is the counting idiom: a missing key is inserted with the value 0 first. So the loop that writes
//   the zeros could be left out here.
// * The same habit is dangerous on a map that you only want to ask: waiting[t] in a condition also inserts. On a
//   const map such as `adj` it does not compile.
// * `const auto& [t, later]` gives names to key and value without a copy. `auto [t, later]` would copy every list.
// * The order of an unordered_map is not defined, so the sort at the end is needed for an answer that can be
//   compared.
// <<< HIDE
