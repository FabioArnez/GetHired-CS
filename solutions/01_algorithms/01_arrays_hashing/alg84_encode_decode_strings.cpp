// alg84 · Encode and Decode a List of Strings
//
// A `string` is a sequence of bytes, and so is the length you store: every text round-trips, whatever its characters.
#include "gym.hpp"

string encode(const vector<string>& strs) {
    // >>> SOLUTION
    string out;
    for (const string& s : strs) {
        out += to_string(s.size());  // the length says where the payload ends, so its content does not matter
        out += '#';
        out += s;
    }
    return out;
    // <<< SOLUTION
}

vector<string> decode(const string& s) {
    // >>> SOLUTION
    vector<string> out;
    size_t i = 0;
    while (i < s.size()) {
        size_t hash = s.find('#', i);  // the first '#' after i ends the length: digits contain none
        size_t len = stoul(s.substr(i, hash - i));
        out.push_back(s.substr(hash + 1, len));
        i = hash + 1 + len;
    }
    return out;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(total length) for both.
// * `out = out + s` copies everything written so far on each round: O(n^2). += appends in place.
// * substr(position, length): the second argument is a length, not an end. A frequent slip for Python programmers.
// * substr copies. For large inputs, string_view gives slices without copies.
// * from_chars parses a number without creating a string and without exceptions.
// <<< HIDE
