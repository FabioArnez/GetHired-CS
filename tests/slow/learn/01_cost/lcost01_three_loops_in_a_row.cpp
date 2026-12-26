// lcost01 · Steps of Three Loops in a Row
#include "gym.hpp"

long long count_steps(long long n) {
    long long steps = n + 3 * n;
    for (long long i = 0; i < n; ++i) steps += i;
    return steps;
}
