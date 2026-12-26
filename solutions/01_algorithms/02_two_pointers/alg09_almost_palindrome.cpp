// alg09 · Valid Palindrome with One Deletion
//
// The tests use ASCII only, so one `char` is one character.
#include "gym.hpp"

bool almost_palindrome(const string& s) {
    // >>> SOLUTION
    auto is_pal = [&](int lo, int hi) {  // is s[lo..hi] (inclusive) a palindrome?
        for (; lo < hi; ++lo, --hi)
            if (s[lo] != s[hi]) return false;
        return true;
    };
    int lo = 0, hi = ssize(s) - 1;
    while (lo < hi && s[lo] == s[hi]) {
        ++lo;
        --hi;
    }
    // If the pointers met, the first call is true at once. Otherwise s[lo] or s[hi] must go: we branch only once, O(n).
    return is_pal(lo + 1, hi) || is_pal(lo, hi - 1);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * For an empty string, s.size() - 1 is not -1 but the largest size_t. ssize (C++20) is signed, so hi becomes -1 and
//   the loop does not start.
// * The lambda captures s by reference ([&]). With [=] it would copy the whole string.
// * substr copies. If you prefer to pass pieces instead of two indices, string_view is a pointer and a length: its
//   substr is O(1).
// * Library version of the check: equal(v.begin(), v.end(), v.rbegin()) for a string_view v.
// <<< HIDE
