// lstk02 · The Time a Task Spends on Itself
//
// An event is a `tuple<string, string, int>`: kind, name, time. The answer is a vector of `pair<string, int>`.
#include "gym.hpp"

vector<pair<string, int>> own_times(const vector<tuple<string, string, int>>& log) {
    // >>> SOLUTION
    struct Running { int started, nested; };  // one entry per running task; nested: time of the tasks inside it
    vector<Running> stack;
    vector<pair<string, int>> result;
    for (const auto& [kind, name, t] : log) {
        if (kind == "start") {
            stack.push_back({t, 0});  // an opener waits, with an empty partial result
        } else {
            auto [started, nested] = stack.back();  // the closer pops what it needs
            stack.pop_back();
            int whole = t - started;
            result.push_back({name, whole - nested});
            // the task around this one must not count this time as its own
            if (!stack.empty()) stack.back().nested += whole;
        }
    }
    return result;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space (the stack is as deep as the nesting).
// * back() returns a reference, so stack.back().nested += whole changes the entry on the stack. After
//   auto top = stack.back(); the same line would change a copy, and nothing would happen.
// * A struct inside the function gives the two numbers names. pair<int, int> works too, but first and second say
//   nothing about what they hold.
// * const auto& in the loop avoids a copy of two strings per event.
// * An explicit stack also survives 50,000 levels of nesting. Recursion that deep needs much more memory per level and
//   can overflow the call stack.
// <<< HIDE
