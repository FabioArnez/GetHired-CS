// lhash07 · Where Did the Page Go?
#include "gym.hpp"

unordered_map<string, string> current_addresses(const unordered_map<string, string>& moved_to) {
    // 1. collect the successors: build a set `has_previous` of every address that a page was moved to.
    // >>> SOLUTION
    unordered_set<string> has_previous;
    for (const auto& [from, to] : moved_to) has_previous.insert(to);
    // <<< SOLUTION
    unordered_map<string, string> result;
    for (const auto& [first, next] : moved_to) {
        // 2. skip what is not a start: go on to the next address if `first` has another address before it.
        // >>> SOLUTION
        if (has_previous.contains(first)) continue;
        // <<< SOLUTION
        string address = first;
        // 3. walk from the start to the end: afterwards `address` is where the page is now.
        // >>> SOLUTION
        for (auto it = moved_to.find(address); it != moved_to.end(); it = moved_to.find(address)) {
            address = it->second;
        }
        // <<< SOLUTION
        result[first] = address;
    }
    return result;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average for n moves, O(n) space.
// * moved_to is const, so moved_to[address] does not compile: [] may insert. Use find, or contains followed by at.
// * while (moved_to.contains(address)) address = moved_to.at(address); is shorter and looks every address up twice.
// * Every step copies a string. const string* address = &first; and address = &it->second; walk without copies. A
//   reference cannot do that: assigning to it would overwrite the string that it refers to.
// * The set could hold string_view, which copies nothing either. That is safe as long as the map does not change.
// <<< HIDE
