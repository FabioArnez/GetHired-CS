## In Rust

`feasible` is a closure that borrows the input. The five steps are the same, but now the type of the candidates is a
decision: they are often larger than any number in the input.

```rust run like=predict1
fn shortest_time(per_job: &[i32], jobs: i32) -> i64 {
    let jobs = i64::from(jobs);
    let feasible = |t: i64| {                           // 2. are t minutes enough?
        let done: i64 = per_job.iter().map(|&m| t / i64::from(m)).sum();
        done >= jobs                                    // 3. more minutes never finish fewer jobs
    };

    let fastest = per_job.iter().min().map_or(0, |&m| i64::from(m));
    let (mut lo, mut hi) = (0, fastest * jobs);         // 1. the candidates; hi is surely enough
    while lo < hi {                                     // 4. the boundary loop, on the candidates
        let mid = lo + (hi - lo) / 2;
        if feasible(mid) {
            hi = mid;                                   //    enough: mid could be the smallest
        } else {
            lo = mid + 1;                               //    not enough, nor is anything smaller
        }
    }
    lo                                                  // 5. the first candidate that is enough
}

fn main() {
    let (a, b, c) = (shortest_time(&[4], 3), shortest_time(&[1, 1], 5), shortest_time(&[5, 10], 4));
    println!("{a} {b} {c}");
}
```

Three things to know:

- Work out the largest candidate before you choose the type. A machine of 10^9 minutes and 10^9 jobs make 10^18: too
  much for an `i32`, fine for an `i64`. An `i32` that overflows panics in a debug build and gives a wrong number in a
  release build.
- Convert the operands, not the result. `i64::from(m * jobs)` multiplies two `i32` values first and is too late.
  `i64::from(m) * i64::from(jobs)` is right.
- Rust never mixes number types on its own, so the compiler shows you each place where an `i32` meets an `i64`.
  `partition_point` is a method of slices only: for a range of candidates you write the loop.
