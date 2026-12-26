// alg19 · Valid Parentheses
#include "gym.hpp"

bool is_valid(const string& s) {
    auto is_pair = [](char a, char b) { return b == (a == '(' ? ')' : a == '[' ? ']' : a == '{' ? '}' : '\0'); };
    string rest = s;
    for (size_t i = 1; i < rest.size();) {
        if (i > 0 && is_pair(rest[i - 1], rest[i])) {
            rest.erase(i - 1, 2);  // delete the pair: moves the rest of the string each time
            --i;
        } else {
            ++i;
        }
    }
    return rest.empty();
}
