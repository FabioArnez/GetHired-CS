// alg90 · Palindromic Substrings: Count and Longest
//
// Characters are plain bytes; the tests use ASCII text only.
#include "gym.hpp"

// >>> HIDE
// How many palindromes have their centre at lo, hi: the same index for odd lengths, neighbours for even ones.
int rings(const string& s, int lo, int hi) {
    int count = 0;
    while (lo >= 0 && hi < ssize(s) && s[lo] == s[hi]) {
        ++count;
        --lo;
        ++hi;
    }
    return count;
}

// <<< HIDE
int count_palindromes(const string& s) {
    // >>> SOLUTION
    int total = 0;
    for (int i = 0; i < ssize(s); ++i) total += rings(s, i, i) + rings(s, i, i + 1);
    return total;
    // <<< SOLUTION
}

string longest_palindrome(const string& s) {
    // >>> SOLUTION
    int start = 0, longest = 0;
    for (int i = 0; i < ssize(s); ++i) {
        int odd = rings(s, i, i), even = rings(s, i, i + 1);
        int length = max(2 * odd - 1, 2 * even);
        if (length > longest) {  // strictly longer: on a tie the earlier one stays
            longest = length;
            start = i - (length - 1) / 2;
        }
    }
    return s.substr(start, longest);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(1) extra space.
// * Build the answer once, at the end. s.substr(...) inside the loop would allocate and copy for every new record.
// * substr(position, length), not (begin, end). For the empty string, substr(0, 0) is allowed: the position may be
//   equal to the size.
// * lo runs to -1, so it must be signed. ssize gives a signed size, and the comparison with hi has no surprise.
// * The count is at most n(n + 1)/2, about 3.1 million for n = 2500. It leaves the range of int only when n > 65535.
// * A table of n * n bools works too. vector<vector<bool>> needs less than 1 MB here, vector<vector<int>> 25 MB.
// <<< HIDE
