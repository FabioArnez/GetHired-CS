// alg21 · Evaluate Reverse Polish Notation
//
// Tokens arrive as strings. Values fit in 64 bits, so use `long long`.
#include "gym.hpp"

long long eval_rpn(const vector<string>& tokens) {
    // >>> SOLUTION
    vector<long long> stack;
    for (const string& t : tokens) {
        if (t.size() > 1 || isdigit(static_cast<unsigned char>(t[0]))) {  // "-5" is a number, "-" is not
            stack.push_back(stoll(t));
            continue;
        }
        long long b = stack.back();  // the right operand is on top
        stack.pop_back();
        long long& a = stack.back();  // the result replaces the left operand
        switch (t[0]) {
            case '+': a += b; break;
            case '-': a -= b; break;
            case '*': a *= b; break;
            case '/': a /= b; break;  // C++ truncates towards zero, as asked
        }
    }
    return stack.back();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * Integer division truncates towards zero in C++, so the Python pitfall (// floors) does not exist here. The sign
//   of % follows the left operand for the same reason.
// * A switch cannot take a string, but it can take its first character.
// * `long long& a` refers into the vector. It stays valid here because nothing is pushed while it is used: push_back
//   may move all elements and leave such a reference dangling.
// * stoll throws invalid_argument for text that is no number, and out_of_range when it does not fit.
// <<< HIDE
