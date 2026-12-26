// alg24 · Basic Calculator II
//
// All values, also those in between, fit in 64 bits but not in 32: use `long long`. The `/` of C++ on integers already
// truncates toward zero.
#include "gym.hpp"

long long calculate(const string& s) {
    // >>> SOLUTION
    vector<long long> terms;  // signed terms; the answer is their sum
    long long num = 0;        // the number being read
    char op = '+';            // the operator that came before num
    for (char c : s + '+') {  // the extra '+' completes the last number
        if (c == ' ') continue;
        if (isdigit(static_cast<unsigned char>(c))) {
            num = num * 10 + (c - '0');
            continue;
        }
        switch (op) {  // num is complete: apply the operator in front of it
            case '+': terms.push_back(num); break;
            case '-': terms.push_back(-num); break;
            case '*': terms.back() *= num; break;
            case '/': terms.back() /= num; break;
        }
        op = c;
        num = 0;
    }
    return accumulate(terms.begin(), terms.end(), 0LL);
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(n) space.
// * accumulate adds in the type of its start value. With 0 instead of 0LL the sum is an int, and large results are
//   wrong without a warning.
// * `s + '+'` makes one copy of the string. Without this sentinel the last number needs a special case, which is easy
//   to get wrong when the text ends in spaces.
// * isdigit takes an int that must be in the range of unsigned char (or EOF): a negative char is undefined behaviour,
//   hence the cast.
// * Only the last term can still change, so two variables (sum of the finished terms, last term) replace the vector:
//   O(1) space.
// <<< HIDE
