// alg09 · Valid Palindrome with One Deletion
#include "gym.hpp"

bool almost_palindrome(const string& s) {
    auto is_pal = [](const string& x) { return equal(x.begin(), x.end(), x.rbegin()); };
    string rest = s;
    while (rest.size() > 1 && rest.front() == rest.back()) rest = rest.substr(1, rest.size() - 2);  // a copy each time
    return rest.size() <= 1 || is_pal(rest.substr(1)) || is_pal(rest.substr(0, rest.size() - 1));
}
