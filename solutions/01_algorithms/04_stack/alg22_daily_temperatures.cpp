// alg22 · Daily Temperatures
#include "gym.hpp"

vector<int> daily_temperatures(const vector<int>& temps) {
    // >>> SOLUTION
    vector<int> wait(temps.size());  // filled with 0
    vector<int> stack;               // days still waiting; their temperatures never rise from bottom to top
    for (int i = 0; i < ssize(temps); ++i) {
        while (!stack.empty() && temps[i] > temps[stack.back()]) {  // day i answers every colder day on top
            wait[stack.back()] = i - stack.back();
            stack.pop_back();
        }
        stack.push_back(i);
    }
    return wait;  // days left on the stack never found a warmer day: they keep 0
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time (every index is pushed once and popped at most once), O(n) space.
// * vector<int> wait(n) has n zeros. wait{n} would be a vector with the single element n: round and curly brackets
//   differ here.
// * Naming a variable `stack` hides std::stack in this function because of `using namespace std`. Legal, but in a
//   real code base leave out the using directive and pick another name.
// * A vector as the stack keeps the indices in one block of memory; reserve(n) saves the moves while it grows.
// * With size_t indices, i - stack.back() is still fine (i is larger), but putting it into an int is a conversion
//   that -Wconversion reports.
// <<< HIDE
