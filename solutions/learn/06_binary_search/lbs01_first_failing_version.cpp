// lbs01 · First Failing Version
//
// `None` is `nullopt` here. `passes` is a function object: call it like a function, `passes(3)`.
#include "gym.hpp"

optional<int> first_failing(int n, const function<bool(int)>& passes) {
    // 1. The test: "version v fails". Along the versions its answers run no, ..., no, yes, ..., yes.
    // 2. Set the range: give `lo` and `hi` their starting values. The answer is one of the numbers from lo to
    //    hi, both included, and the largest of them must stand for "no version fails".
    // >>> SOLUTION
    int lo = 1, hi = n + 1;
    // === STUB
    // int lo, hi;
    // // TODO: your code here
    // throw NotImplemented();
    // <<< SOLUTION
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;  // 3. look at the middle: lo <= mid < hi
        // 4. Throw away a half, using `passes(mid)`. Whichever branch runs, the range must get smaller.
        // >>> SOLUTION
        if (passes(mid)) lo = mid + 1;  // so does everything before it: the first failure is to the right
        else hi = mid;                  // mid fails: it could be the first failure, so keep it
        // <<< SOLUTION
    }
    // 5. lo == hi: the boundary. Return it, or nullopt if it is the number that stands for "no version fails".
    // >>> SOLUTION
    if (lo > n) return nullopt;
    return lo;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(log n) calls of passes, O(1) space.
// * lo + (hi - lo) / 2 is the point of the well-known version of this problem: with n close to 2^31 - 1, the sum lo +
//   hi overflows an int, which is undefined behaviour. Here n + 1 has the same limit: say it, or use long long.
// * `lo <= n ? lo : nullopt` does not compile, because the two sides have different types. Write two returns, or
//   `optional(lo)`.
// * A std::function costs an indirect call each time. A template parameter (`auto&& passes`) lets the compiler inline
//   the check. With 20 calls it makes no difference.
// * partition_point needs iterators. The header <ranges> has views::iota(1, n + 1), which gives them for plain
//   numbers: *ranges::partition_point(views::iota(1, n + 1), passes) is the first version that fails, or n + 1.
// <<< HIDE
