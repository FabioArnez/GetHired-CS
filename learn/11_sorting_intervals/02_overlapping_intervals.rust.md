## In Rust

The sweep is the same: sort by start, then carry the start of the group and its furthest end. An interval is an array
of two numbers.

```rust run like=trace1
fn time_in_use(bookings: &[[i32; 2]]) -> i32 {
    let mut xs = bookings.to_vec(); // a copy, so that the caller's list stays as it is
    xs.sort();
    let [mut first, mut far] = xs[0];
    let mut total = 0;
    for &[start, end] in &xs[1..] {
        if start > far {
            total += far - first; // a gap: the group is finished
            (first, far) = (start, end);
        } else {
            far = far.max(end);
        }
    }
    total + (far - first) // the last group
}

fn main() {
    println!("{}", time_in_use(&[[6, 9], [1, 3], [12, 14], [2, 7], [4, 5], [14, 17]]));
}
```

Arrays and tuples are compared item by item, so the plain `sort` orders by start and then by end. For another order
you give a key:

```rust
let mut xs = [[1, 9], [3, 4], [6, 7]];
xs.sort_by_key(|x| x[1]); // by end
```

Three things to know:

- `[start, end]` as a pattern needs the type `[i32; 2]`. LeetCode gives `Vec<Vec<i32>>`, whose length the compiler
  does not know: write `let (start, end) = (x[0], x[1]);` there.
- `(first, far) = (start, end);` without `let` changes the two variables. With `let` in front, it would create two new
  ones that end with the block, and the group would never move on. The compiler only warns about unused variables.
- `xs[0]` and `&xs[1..]` panic on an empty list. `let Some((head, rest)) = xs.split_first() else { return 0 };`
  handles that case and gives you both parts.
