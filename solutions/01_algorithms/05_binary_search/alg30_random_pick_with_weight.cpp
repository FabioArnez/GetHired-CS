// alg30 · Random Pick with Weight
//
// `random` replaces the `rng` object: call `random()` for the next number in [0, 1), once per pick.
#include "gym.hpp"

class WeightedPicker {
public:
    WeightedPicker(const vector<int>& weights, function<double()> random) : random(std::move(random)) {
        // >>> SOLUTION
        prefix.resize(weights.size());
        partial_sum(weights.begin(), weights.end(), prefix.begin(), plus<long long>());
        // === STUB
        // // TODO: precompute whatever pick() needs
        // throw NotImplemented();
        // <<< SOLUTION
    }

    int pick() {
        // >>> SOLUTION
        double x = random() * prefix.back();  // a uniform point on [0, W)
        // First i with prefix[i] > x. An index of weight 0 has an empty interval, so it is never chosen.
        return upper_bound(prefix.begin(), prefix.end(), x) - prefix.begin();
        // <<< SOLUTION
    }

private:
    function<double()> random;
    // >>> SOLUTION
    vector<long long> prefix;  // prefix[i] = weights[0] + ... + weights[i]
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
};

// >>> HIDE
// Notes
// -----
// Complexity: O(n) to build, O(log n) per pick, O(n) memory.
// * upper_bound finds the first element greater than x, lower_bound the first that is not less. Here a point exactly
//   on a border belongs to the next interval, hence upper_bound.
// * The sum of 10^5 weights may not fit in an int. partial_sum adds in the type of the input unless told otherwise,
//   which is why plus<long long> is passed (and the vector alone being long long would not help).
// * std::discrete_distribution does the whole job; in an interview, say so and then write this.
// * For your own random numbers: mt19937 gen(seed); uniform_real_distribution<double> u(0, 1); u(gen).
// <<< HIDE
