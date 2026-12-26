// lpy07 · Cancel Equal Neighbours
//
// A string can be used as a stack of letters: it has `empty`, `back`, `push_back` and `pop_back`, as a vector has.
#include "gym.hpp"

string cancel_pairs(const string& s) {
    string kept;  // 1. who leaves first? the most recent survivor: a stack, top on the right
    for (char ch : s) {
        bool meets_partner = false;
        // 2. Check before you take: set `meets_partner` to true if there is a survivor on top of the stack
        //    and it is equal to ch, and to false otherwise.
        // >>> SOLUTION
        meets_partner = !kept.empty() && kept.back() == ch;
        // <<< SOLUTION
        if (meets_partner) {
            // 3. Take from the cheap end: the survivor on top disappears together with ch.
            // >>> SOLUTION
            kept.pop_back();
            // <<< SOLUTION
        } else {
            // 4. Put the new item in at the right end: ch survives for now.
            // >>> SOLUTION
            kept.push_back(ch);
            // <<< SOLUTION
        }
    }
    return kept;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and O(n) space. Each letter is pushed at most once and popped at most once.
// * back() and pop_back() on an empty string are undefined behaviour, not an exception. && stops at the first false
//   part, so back() is never called on an empty string here.
// * std::stack<char> has the same operations under other names (top, push, pop), but you cannot read it from the
//   bottom. The string is the stack and the answer at once.
// * pop_back returns nothing. To use the value, read back() first.
// * kept.erase(0, 1) and kept.insert(0, 1, ch) would use the left end as the top: O(n) each.
// <<< HIDE
