// alg66 · Letter Combinations of a Phone Number
//
// `KEYPAD` is an array here instead of a dict: `KEYPAD[4]` holds the letters of digit 4. The places 0 and 1 are empty.
#include "gym.hpp"

const array<string, 10> KEYPAD = {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

vector<string> letter_combinations(const string& digits) {
    // >>> SOLUTION
    if (digits.empty()) return {};  // no digits, no combinations: not one empty string
    vector<string> out;
    string path;
    function<void(size_t)> backtrack = [&](size_t k) {
        if (k == digits.size()) {
            out.push_back(path);
            return;
        }
        for (char letter : KEYPAD[digits[k] - '0']) {
            path.push_back(letter);  // choose
            backtrack(k + 1);        // explore
            path.pop_back();         // un-choose
        }
    };
    backtrack(0);
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * 4^n) time and output, O(n) extra space.
// * std::string can be changed, so it is the path itself: no list of characters and no join.
// * digits[k] is a character code. Without - '0' the index would be 50 for '2', far outside the array.
// * If KEYPAD were a map, KEYPAD[x] would not compile on a const map, because operator[] may insert. Use at() or find.
// * Short strings are stored inside the string object itself (small string optimization), so the 11664 results of
//   eight digits need no allocation of their own in the common libraries.
// * A global string object may need code that runs before main starts. constexpr array<string_view, 10> never does.
// <<< HIDE
