## In Rust

Counting works the same way: loops in a row add, loops inside loops multiply. Only the lines that hide a loop look
different. Here is the program that watches the count grow.

```rust run like=run1
fn one_loop(n: u64) -> u64 {
    let mut steps = 0;
    for _ in 0..n {
        steps += 1;
    }
    steps
}

fn two_nested_loops(n: u64) -> u64 {
    let mut steps = 0;
    for _ in 0..n {
        for _ in 0..n {
            steps += 1;
        }
    }
    steps
}

fn halving_loop(mut n: u64) -> u64 {
    let mut steps = 0;
    while n > 1 {
        n /= 2; // keep half of what is left, rounded down
        steps += 1;
    }
    steps
}

fn main() {
    println!("       n   one loop   halving loop   two nested loops");
    for n in [10, 100, 1000] {
        let (one, halving, two) = (one_loop(n), halving_loop(n), two_nested_loops(n));
        println!("{n:8} {one:10} {halving:14} {two:18}");
    }
}
```

These lines show no loop and contain one:

| the line | what it does | cost |
|---|---|---|
| `v.contains(&x)`, `v.iter().max()` | reads the elements one by one | O(n) |
| `v.insert(0, x)`, `v.remove(0)` | moves every element one place | O(n) |
| `v.clone()`, `v[1..].to_vec()` | copies the elements | O(n) |
| `s.chars().nth(i)` | walks from the start of the text to character i | O(i) |

Three things to know:

- `&v[1..]` is a view and costs O(1). In Python the same slice is a copy. In Rust a copy has a name that you can see:
  `clone`, `to_vec`, `collect`, `to_string`. Look for these words inside loops.
- An iterator chain is a loop. `v.iter().max()` inside a `for` over the same n elements makes O(n²).
- Before you time a program, build it with `--release`. A debug build is often more than 10 times slower. That is a
  constant factor, so the class stays the same, but the seconds mean nothing.
