// alg90 · Palindromic Substrings: Count and Longest
#include "gym.hpp"

bool is_palindrome(const string& s, int lo, int hi) {
    while (lo < hi)
        if (s[lo++] != s[hi--]) return false;
    return true;
}

int count_palindromes(const string& s) {
    int total = 0;
    for (int i = 0; i < ssize(s); ++i)
        for (int j = i; j < ssize(s); ++j) total += is_palindrome(s, i, j);
    return total;
}

string longest_palindrome(const string& s) {
    int start = 0, longest = 0;
    for (int i = 0; i < ssize(s); ++i)
        for (int j = i; j < ssize(s); ++j)
            if (is_palindrome(s, i, j) && j - i + 1 > longest) {
                start = i;
                longest = j - i + 1;
            }
    return s.substr(start, longest);
}
