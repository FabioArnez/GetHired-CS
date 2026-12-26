// alg23 · Minimum Remove to Make Valid Parentheses
#include "gym.hpp"

string min_remove_to_make_valid(const string& s) {
    // >>> SOLUTION
    vector<bool> keep(s.size(), true);
    vector<int> open;  // indices of '(' not matched yet
    for (int i = 0; i < ssize(s); ++i) {
        if (s[i] == '(') {
            open.push_back(i);
        } else if (s[i] == ')') {
            if (open.empty()) keep[i] = false;  // nothing to close: this ')' can never be matched
            else open.pop_back();               // matches the most recent open '('
        }
    }
    for (int i : open) keep[i] = false;  // openers never closed

    string out;
    for (int i = 0; i < ssize(s); ++i)
        if (keep[i]) out += s[i];
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * s.erase(i, 1) moves everything behind i, so one erase per bracket is O(n^2). It also shifts the indices that are
//   already on the stack.
// * Without flags: work on a copy, overwrite each bad bracket with a character that cannot occur, and call
//   std::erase(copy, mark) once at the end (C++20). It is the old erase(remove(..), end()) in one call, O(n).
// * vector<bool> stores single bits. keep[i] returns a small helper object and not a bool&, so `auto& k = keep[i]`
//   does not compile. vector<char> avoids such surprises.
// * out += c is amortised O(1). `out = out + c` copies the string every time.
// <<< HIDE
