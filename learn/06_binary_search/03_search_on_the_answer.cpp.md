## In C++

`feasible` is a lambda that captures the input with `[&]`. The five steps are the same, but now the type of the
candidates is a decision: they are often larger than any number in the input.

```cpp run like=predict1
long long shortest_time(const vector<int>& per_job, int jobs) {
    auto feasible = [&](long long t) {                 // 2. are t minutes enough?
        long long done = 0;
        for (int m : per_job) done += t / m;
        return done >= jobs;                           // 3. more minutes never finish fewer jobs
    };

    long long fastest = *min_element(per_job.begin(), per_job.end());
    long long lo = 0, hi = fastest * jobs;             // 1. the candidates; hi is surely enough
    while (lo < hi) {                                  // 4. the boundary loop, on the candidates
        long long mid = lo + (hi - lo) / 2;
        if (feasible(mid)) {
            hi = mid;                                  //    enough: mid could be the smallest
        } else {
            lo = mid + 1;                              //    not enough, nor is anything smaller
        }
    }
    return lo;                                         // 5. the first candidate that is enough
}

int main() {
    cout << shortest_time({4}, 3) << " " << shortest_time({1, 1}, 5) << " "
         << shortest_time({5, 10}, 4) << "\n";
}
```

Three things to know:

- Work out the largest candidate before you choose the type. A machine of 10^9 minutes and 10^9 jobs make 10^18: too
  much for an `int`, fine for a `long long`. `hi`, `mid` and every sum inside `feasible` need the large type.
- The type of the operands decides, not the type of the result. `long long hi = m * jobs;` with two `int` values
  overflows before the result is stored. Convert one operand first: `1LL * m * jobs`.
- `t / m` cuts the fraction off, which is what "finished jobs" needs. For positive integers, "rounded up" is
  `(a + b - 1) / b`. Do not go through `double` and `ceil`: a `double` holds only about 15 digits exactly.
