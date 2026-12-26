// alg19 · Valid Parentheses
#include "gym.hpp"

bool is_valid(const string& s) {
    // >>> SOLUTION
    vector<char> expected;  // the closers we still wait for, the next one on top
    for (char c : s) {
        switch (c) {
            case '(': expected.push_back(')'); break;
            case '[': expected.push_back(']'); break;
            case '{': expected.push_back('}'); break;
            default:  // a closer must be exactly the one on top
                if (expected.empty() || expected.back() != c) return false;
                expected.pop_back();
        }
    }
    return expected.empty();  // what is left was opened but never closed
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * back() and pop_back() on an empty vector are undefined behaviour: the program may go on with a wrong answer. Test
//   empty() first.
// * std::stack is only a wrapper (around a deque by default) that hides everything but the top. A vector, or even a
//   string, does the same and is usually faster.
// * Storing the closer that must come next avoids a map from closers to openers.
// * A case without break runs into the next one. [[fallthrough]] marks the places where that is intended.
// <<< HIDE
