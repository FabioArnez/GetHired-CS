// lpy05 · Where Does Each One First Appear?
#include "gym.hpp"

vector<int> first_positions(const vector<string>& items, const vector<string>& queries) {
    unordered_map<string, int> where;  // 1. the lookup table: item -> the first position where it appears
    for (int i = 0; i < ssize(items); ++i) {  // 2. build the table in one pass over the items
        // 3. store position i for this item, unless the item already has a position (an earlier one).
        // >>> SOLUTION
        where.try_emplace(items[i], i);  // does nothing if the key is there
        // <<< SOLUTION
    }
    vector<int> answers;
    for (const string& query : queries) {  // 4. one lookup per query: no searching
        // 5. append the position stored for this query, or -1 if the query is not a key of the table.
        // >>> SOLUTION
        auto it = where.find(query);
        answers.push_back(it == where.end() ? -1 : it->second);
        // <<< SOLUTION
    }
    return answers;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + q) time on average, O(d) extra space for d distinct items.
// * try_emplace, insert and emplace keep the old value of a key that is there. where[item] = i replaces it, and then
//   the table holds the last position.
// * where[query] is not a question: for an unknown query it inserts the key with the value 0, and 0 looks like a
//   position. There is no get with a default value, so find is the way.
// * contains(query) and then at(query) is right too. It computes the hash twice, find only once.
// * The table copies every key. unordered_map<string_view, int> would only point to the caller's strings, which live
//   longer than the table here.
// <<< HIDE
