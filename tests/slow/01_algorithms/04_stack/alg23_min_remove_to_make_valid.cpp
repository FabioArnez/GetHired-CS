// alg23 · Minimum Remove to Make Valid Parentheses
#include "gym.hpp"

string min_remove_to_make_valid(const string& s) {
    string out = s;
    vector<int> open;
    for (int i = 0; i < ssize(out); ++i) {
        if (out[i] == '(') {
            open.push_back(i);
        } else if (out[i] == ')') {
            if (!open.empty()) open.pop_back();
            else out.erase(i--, 1);  // moves the rest of the string each time
        }
    }
    for (int k = ssize(open) - 1; k >= 0; --k) out.erase(open[k], 1);
    return out;
}
