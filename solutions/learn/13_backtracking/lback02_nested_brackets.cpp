// lback02 · Every Way to Nest Brackets
#include "gym.hpp"

vector<string> nestings(int n) {
    // >>> SOLUTION
    vector<string> result;
    string path;  // ONE string for the whole search

    // opened and closed: how many "(" and how many ")" the path holds.
    function<void(int, int)> extend = [&](int opened, int closed) {
        if (ssize(path) == 2 * n) {
            result.push_back(path);
            return;
        }
        if (opened < n) {  // a "(" is allowed while one is left
            path.push_back('(');
            extend(opened + 1, closed);
            path.pop_back();
        }
        if (closed < opened) {  // a ")" is allowed while a bracket is open
            path.push_back(')');
            extend(opened, closed + 1);
            path.pop_back();
        }
    };

    extend(0, 0);
    return result;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: the number of results (the Catalan numbers, 4862 for n = 9) times 2n.
// * A string can be changed in place and works as the path: push_back and pop_back add and remove one char. No list
//   of characters and no join at the end.
// * path + "(" as an argument builds a new string in every call. That needs no undo, and costs a copy at each step.
// * '(' is a char and "(" is a string: push_back takes only the char.
// * The two counts are parameters by value. Each call has its own, so there is nothing to undo for them.
// <<< HIDE
