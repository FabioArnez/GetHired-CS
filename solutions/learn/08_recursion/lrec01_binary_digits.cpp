// lrec01 · The Binary Digits of a Number
//
// `n` can be as large as 10^18, so it is a `long long`. Do not use `bitset`, `format` or `to_chars` to convert.
#include "gym.hpp"

string to_binary(long long n) {
    // 1. base case: 0 and 1 are their own binary digits.
    // >>> SOLUTION
    if (n < 2) return to_string(n);
    // <<< SOLUTION
    string rest = to_binary(n / 2);  // 2. smaller call: the digits of n without its last binary digit
    // 3. one step: put the last binary digit of n where it belongs.
    // >>> SOLUTION
    return rest + to_string(n % 2);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: one call for each binary digit, about log2(n) of them, and the same depth: 60 frames for 10^18.
// * With `int n` the caller's 10^18 would be cut to 32 bits without an error. Compilers warn only with -Wconversion.
// * `rest + (n % 2)` does not compile, but `rest += n % 2` does: it appends the character with the code 0 or 1. Write
//   to_string(n % 2) or char('0' + n % 2).
// * rest.push_back(..) and `return rest;` avoid building a new string in every call: the result is moved out.
// * The library: format("{:b}", n) in C++20. bitset<64>(n).to_string() always gives 64 digits, with leading zeros.
// <<< HIDE
