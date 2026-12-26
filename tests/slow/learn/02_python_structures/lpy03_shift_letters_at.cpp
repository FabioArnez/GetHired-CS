// lpy03 · Shift the Letters at Given Positions
#include "gym.hpp"

string shift_at(const string& text, const vector<pair<int, int>>& moves) {
    string result = text;
    for (auto [position, shift] : moves) {
        char letter = 'a' + ((result[position] - 'a' + shift) % 26 + 26) % 26;
        result = result.substr(0, position) + letter + result.substr(position + 1);
    }
    return result;
}
