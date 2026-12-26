// lback03 · Dice That Add Up
#include "gym.hpp"

vector<vector<int>> dice_rolls(int k, int total) {
    vector<vector<int>> result;
    vector<int> path;  // the faces rolled so far

    // `left` is what the dice that are not yet in the path must add up to.
    function<void(int)> extend = [&](int left) {
        if (ssize(path) == k) {
            if (left == 0) result.push_back(path);
            return;
        }
        int rest = k - ssize(path) - 1;          // the dice still to roll after this one
        for (int face = 1; face <= 6; ++face) {  // the faces in rising order
            // 1. Check, too small: `face` is so small that the other `rest` dice cannot make up what is
            //    missing. Go on to the next face.
            // >>> SOLUTION
            if (left - face > 6 * rest) continue;
            // <<< SOLUTION
            // 1. Check, too large: `face` leaves less than the other `rest` dice show at the least.
            //    Decide: go on to the next face, or leave the loop?
            // >>> SOLUTION
            if (left - face < rest) break;
            // <<< SOLUTION
            path.push_back(face);  // 2. choose
            extend(left - face);   // 3. explore
            path.pop_back();       // 4. undo
        }
    };

    extend(total);
    return result;
}

// >>> HIDE
// Notes
// -----
// Complexity: at most (number of results) * (k + 1) calls, because every call can be completed.
// * `int rest` with ssize keeps the sign. After `auto rest = k - path.size() - 1` the type has no sign, and the
//   comparison with a negative left - face gives the wrong answer.
// * A fast language does not save a search without the checks: 6^12 is about two billion paths, which takes many
//   seconds in C++ too. One more die multiplies that by six.
// * break leaves only the for loop, never the function. In a switch it would leave the switch and not the loop.
// <<< HIDE
