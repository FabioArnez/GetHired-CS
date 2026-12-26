// lcost01 · Steps of Three Loops in a Row
//
// A C++ integer has a limit, and for n = 10^12 the answer has more than 64 bits. So here n is at most 3 * 10^9, and
// all numbers are `long long`.
#include "gym.hpp"

long long count_steps(long long n) {
    // Step 1, name n: here n is the argument itself.
    // Part A is one loop of n rounds.
    long long part_a = n, part_b = 0, part_c = 0;
    // Step 3, loops inside loops multiply. Part B: n outer rounds, and the inner loop always makes 3 rounds.
    // >>> SOLUTION
    part_b = 3 * n;
    // <<< SOLUTION
    // Step 3 again. In part C the inner loop depends on i: it makes 0 rounds, then 1, then 2, ... up to n - 1.
    // Add those up with a formula.
    // >>> SOLUTION
    part_c = n * (n - 1) / 2;
    // <<< SOLUTION
    // Step 2, loops in a row add.
    return part_a + part_b + part_c;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) time for the formulas. The program that they describe is O(n^2).
// * The product is computed before the division, so n * (n - 1) must fit. For n = 3 * 10^9 it is just below the limit
//   of 9.2 * 10^18. To go further, halve the even one of the two factors before you multiply.
// * With `int n` the product already overflows at n = 46 342, whatever the type of the variable that receives it.
// * `/` on two integers cuts off the fraction. One of n and n - 1 is even, so nothing is lost here.
// * A compiler that optimises may turn the loops of the program into this formula by itself. Do not count on it.
// <<< HIDE
