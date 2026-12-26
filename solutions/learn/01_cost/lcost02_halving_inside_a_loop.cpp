// lcost02 · Steps of a Halving Loop Inside a Loop
//
// The answer for n = 10^12 has 14 digits, so the numbers are `long long`.
#include "gym.hpp"

long long count_steps(long long n) {
    // >>> SOLUTION
    // Halving is log n: count the rounds of the while loop once. It starts from n for every i,
    // so the count is the same in each of the n outer rounds.
    int halvings = 0;
    for (long long size = n; size > 1; size /= 2) ++halvings;
    // Loops inside loops multiply (n * halvings); loops in a row add (+ n).
    return n * halvings + n;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) time, about 40 rounds for n = 10^12. The program that it describes is O(n log n).
// * n * halvings is computed in 64 bits, because one side is a long long: the int is widened first.
// * size must be a long long too. An int would cut off the upper bits of n before the loop starts, without a word.
// * The number of halvings is the position of the highest bit: bit_width((unsigned long long)n) - 1 for n >= 1, from
//   <bit> (C++20).
// * (int)log2(n) is right for these n, but not for every long long: log2 of 2^49 - 1 is rounded up to 49. A count with
//   integers has no such border.
// <<< HIDE
