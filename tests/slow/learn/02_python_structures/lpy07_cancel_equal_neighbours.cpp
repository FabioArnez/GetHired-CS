// lpy07 · Cancel Equal Neighbours
#include "gym.hpp"

string cancel_pairs(const string& s) {
    string kept;  // the top is at the left end
    for (char ch : s) {
        if (!kept.empty() && kept.front() == ch) kept.erase(0, 1);
        else kept.insert(0, 1, ch);
    }
    reverse(kept.begin(), kept.end());
    return kept;
}
