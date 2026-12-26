// lpy03 · Shift the Letters at Given Positions
//
// A C++ string can be changed: letters[i] = 'x' writes one letter. So it needs no list of letters.
// `%` keeps the sign of the left side: -1 % 26 is -1 here, and not 25 as in Python.
#include "gym.hpp"

string shift_at(const string& text, const vector<pair<int, int>>& moves) {
    string letters = text;  // 1. a copy: its letters can be changed, and the caller's text stays as it is
    for (auto [position, shift] : moves) {  // 2. every move is a pair, unpacked into two names
        // 3. replace the letter at `position`: letter -> number 0..25, add `shift`, wrap round (the result must not
        //    be negative), number -> letter.
        // >>> SOLUTION
        int number = (letters[position] - 'a' + shift) % 26;  // -25 to 25
        if (number < 0) number += 26;
        letters[position] = 'a' + number;
        // <<< SOLUTION
    }
    // 4. return the text after all the moves.
    // >>> SOLUTION
    return letters;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time, O(n) extra space for the copy.
// * A char is a small integer: letters[position] - 'a' is an int from 0 to 25, with no `ord`. Storing 'a' + number in a
//   char converts back, with no `chr`.
// * ((x % 26) + 26) % 26 is the same wrap in one line. A number outside a to z would be stored without any error.
// * letters.substr(0, i) + c + letters.substr(i + 1) copies the whole text for every move: O(n * m), as in Python.
// * If the caller does not need the old text, take the parameter by value (`string text`) and change it directly.
// <<< HIDE
