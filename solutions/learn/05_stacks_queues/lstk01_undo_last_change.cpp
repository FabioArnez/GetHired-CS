// lstk01 · Undo the Last Change
//
// All tuples in a vector have one type, so an "undo" comes with an empty key and the value 0: `{"undo", "", 0}`.
#include "gym.hpp"

unordered_map<string, int> apply_commands(const unordered_map<string, int>& settings,
                                          const vector<tuple<string, string, int>>& commands) {
    unordered_map<string, int> current = settings;  // a copy, so that the caller's map stays as it was
    vector<pair<string, int>> history;  // the changes that can still be taken back, the most recent at the back
    for (const auto& [kind, key, value] : commands) {  // 1. walk the input once
        if (kind == "set") {
            // 2. Push what opens. A change is open until it is taken back. Push what an undo will need:
            //    the key, and the value that the setting has now, before the change.
            // >>> SOLUTION
            history.push_back({key, current[key]});
            // <<< SOLUTION
            current[key] = value;
        } else {
            // 3. A closer pops what it needs. Take the most recent open change off the stack and put the old
            //    value back. Check first: an undo with nothing to take back does nothing.
            // >>> SOLUTION
            if (!history.empty()) {
                auto [name, old] = history.back();
                history.pop_back();
                current[name] = old;
            }
            // <<< SOLUTION
        }
    }
    // 4. At the end, the stack holds the changes that were never taken back. Nothing asks for them here.
    return current;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per command on average, O(n) time in all. O(n) space.
// * pop_back returns nothing, so read back() first. auto [name, old] makes a copy, which is needed here: with
//   auto& the names would refer to an element that pop_back destroys.
// * back() and pop_back() on an empty vector are undefined behaviour, not an error message.
// * current[key] is safe, because every key exists. With at(key) an unknown key would throw instead of appearing.
// * The usual type for commands of different shapes is variant<Set, Undo> with two small structs, read with visit or
//   get_if.
// <<< HIDE
