// alg69 · Coin Change
//
// A coin can be 2^31 - 1, the largest `int`: adding anything to it overflows. There is no recursion limit as in
// Python, but a recursion that is too deep crashes the program, so aim for a loop here as well.
#include "gym.hpp"

int coin_change(const vector<int>& coins, int amount) {
    // >>> SOLUTION
    const int unreachable = amount + 1;  // more coins than any answer can use, because every coin is >= 1
    vector<int> best(amount + 1, unreachable);  // best[a]: fewest coins that sum to exactly a
    best[0] = 0;
    for (int a = 1; a <= amount; ++a)
        for (int c : coins)
            if (c <= a) best[a] = min(best[a], best[a - c] + 1);  // the last coin was c
    return best[amount] == unreachable ? -1 : best[amount];
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(amount * k) time for k coins, O(amount) space.
// * INT_MAX as "unreachable" is the classic mistake: INT_MAX + 1 overflows, and the negative result wins every min.
//   amount + 1 is large enough and safe to add to.
// * Subtracting (a - c after the test c <= a) cannot overflow. Going forward, a + c can, for the largest coin.
// * vector<int> best(n, x) makes n copies of x; vector<int> best{n, x} is a vector with the two elements n and x.
// * With the coins sorted, the inner loop can break at the first coin that is too large.
// <<< HIDE
