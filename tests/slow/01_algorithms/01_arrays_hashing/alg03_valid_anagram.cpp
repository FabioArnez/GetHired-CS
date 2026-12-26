// alg03 · Valid Anagram
#include "gym.hpp"

bool is_anagram(const string& s, const string& t) {
    string rest = t;  // cross out each letter of s
    for (char c : s) {
        size_t at = rest.find(c);
        if (at == string::npos) return false;
        rest.erase(at, 1);
    }
    return rest.empty();
}
