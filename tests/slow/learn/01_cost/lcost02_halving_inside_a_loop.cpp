// lcost02 · Steps of a Halving Loop Inside a Loop
#include "gym.hpp"

long long count_steps(long long n) {
    long long steps = 0;
    for (long long i = 0; i < n; ++i) {
        for (long long size = n; size > 1; size /= 2) ++steps;
        ++steps;
    }
    return steps;
}
