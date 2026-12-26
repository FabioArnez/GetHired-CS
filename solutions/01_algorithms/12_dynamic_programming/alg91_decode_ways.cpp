// alg91 · Decode Ways
//
// The tests stay below 2^63, so `long long` is enough for the count.
#include "gym.hpp"

long long num_decodings(const string& s) {
    // >>> SOLUTION
    long long before = 0, ways = 1;  // for the prefixes that end one character earlier, and here
    for (size_t i = 0; i < s.size(); ++i) {
        long long now = 0;
        if (s[i] != '0') now += ways;  // s[i] alone
        if (i > 0) {
            int pair = (s[i - 1] - '0') * 10 + (s[i] - '0');
            if (10 <= pair && pair <= 26) now += before;  // the last two digits together
        }
        before = ways;
        ways = now;
    }
    return ways;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) space.
// * '7' - '0' is 7: characters are small integers, and the digits follow each other.
// * 10 <= pair <= 26 compiles, but it means (10 <= pair) <= 26, which is always true. Write both comparisons.
// * The answer grows like the Fibonacci numbers: it leaves 32 bits after about 45 digits, 64 bits after about 90.
// <<< HIDE
