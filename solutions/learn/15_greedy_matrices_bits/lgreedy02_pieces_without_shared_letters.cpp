// lgreedy02 · Pieces Without Shared Letters
//
// A `string` is a row of bytes. The tests use ASCII characters only, so one `char` is one character.
#include "gym.hpp"

vector<int> piece_lengths(const string& s) {
    // >>> SOLUTION
    array<int, 256> last{};
    for (int i = 0; i < ssize(s); ++i) last[(unsigned char)s[i]] = i;  // later occurrences overwrite earlier ones

    vector<int> lengths;
    int start = 0;  // where the current piece began
    int reach = 0;  // the current piece must go at least this far
    for (int i = 0; i < ssize(s); ++i) {
        reach = max(reach, last[(unsigned char)s[i]]);  // push the reach
        if (i == reach) {  // nothing in the piece occurs further right: cut here
            lengths.push_back(i - start + 1);
            start = i + 1;
        }
    }
    return lengths;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space: a table of 256 numbers, whatever the string.
// * char may be signed. For a byte above 127, last[s[i]] would then use a negative index. The cast to unsigned char
//   prevents that.
// * For lowercase letters only, the usual table is int last[26] with the index s[i] - 'a'. Here other characters are
//   allowed.
// * s.rfind(c) inside the second loop gives the same answers, but it searches the string again for every character:
//   O(n^2).
// * The {} behind the array sets all numbers to 0. Without it, a local array holds whatever was in memory.
// <<< HIDE
