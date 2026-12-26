## In Rust

The three parts look the same. What differs is the bottom of the stack: Rust does not count frames, and there is no
`RecursionError`.

```rust run like=trace1
fn digit_sum(n: u32) -> u32 {
    if n < 10 {
        return n;                 // 1. base case: one digit is its own sum
    }
    let rest = digit_sum(n / 10); // 2. smaller call: the number without its last digit
    n % 10 + rest                 // 3. one step: add the last digit
}

fn main() {
    println!("{}", digit_sum(52836));
}
```

A list that holds numbers and lists is an `enum`: an item is either the one or the other, and `match` takes it apart.

```rust
pub enum Item {
    Number(i32),
    List(Vec<Item>),
}

fn count_value(items: &[Item], target: i32) -> i32 {
    let mut count = 0;
    for item in items {                                          // the loop goes across one list
        match item {
            Item::List(inner) => count += count_value(inner, target), // the recursion goes down
            Item::Number(x) if *x == target => count += 1,
            Item::Number(_) => {}
        }
    }
    count
}
```

Four things to know:

- A recursion that goes too deep ends the program: `thread 'main' has overflowed its stack`. This is not a panic, and
  nothing can catch it. The main thread usually has 8 MB, a thread that you start yourself has 2 MB. That is enough
  for about 100,000 frames of a small function, not for a million.
- `&nums[1..]` is a pointer and a length, not a copy. The recursion on "the rest of the slice", which is slow in
  Python, costs O(1) for each call here. The depth stays n, so for a long list a loop is still the right choice.
- A type that contains itself directly has no finite size (E0072). Put a `Vec` or a `Box` in between.
- A closure cannot call itself. Write a small `fn`, also inside another function if you like. It cannot see the
  variables around it, so pass everything it needs.
