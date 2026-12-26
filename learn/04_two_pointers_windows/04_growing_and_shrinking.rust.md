## In Rust

The template is the same: a `for` loop moves `right`, and a `while` loop inside it moves `left`.

```rust run like=trace1
fn longest_within(nums: &[i32], budget: i64) -> usize {
    let mut left = 0;
    let mut total = 0;                       // the window state: the sum of nums[left..=right]
    let mut best = 0;
    for (right, &x) in nums.iter().enumerate() {
        total += i64::from(x);               // 1. grow
        while total > budget {               // 2. shrink, while the window is not valid
            total -= i64::from(nums[left]);
            left += 1;
        }
        best = best.max(right + 1 - left);   // 3. record
    }
    best
}

fn main() {
    println!("{}", longest_within(&[3, 1, 2, 4, 1, 1, 1], 5));
}
```

Three things to know:

- Write the length as `right + 1 - left`. An empty window has `left == right + 1`, and `right - left + 1` then panics,
  because the subtraction goes below 0 before the 1 is added.
- For the shortest window, start with `usize::MAX` or with an `Option<usize>` that is `None`. Do not add to `usize::MAX`:
  that overflows.
- A window over text needs positions. Take `s.as_bytes()` for ASCII, or collect a `Vec<char>`. `s.chars().nth(left)` walks
  from the start of the text every time, which turns O(n) into O(n^2).
