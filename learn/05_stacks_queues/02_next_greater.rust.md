## In Rust

The stack is a `Vec<usize>` of positions. "Never answered" is `None`.

```rust run like=trace1
fn next_greater(nums: &[i32]) -> Vec<Option<i32>> {
    let mut answer = vec![None; nums.len()];    // 4. whoever is never answered keeps None
    let mut stack: Vec<usize> = Vec::new();     // positions that still wait for a larger value
    for (j, &x) in nums.iter().enumerate() {    // 1. walk the input once
        while let Some(&i) = stack.last() {     // 2. answer the waiting items
            if nums[i] >= x {
                break;
            }
            answer[i] = Some(x);
            stack.pop();
        }
        stack.push(j);                          // 3. then wait yourself
    }
    answer
}

fn main() {
    println!("{:?}", next_greater(&[3, 8, 4, 1, 5, 9]));
}
```

The condition also fits into one line, when the position is not needed before the pop:

```rust part
while stack.last().is_some_and(|&i| nums[i] < x) {
    let i = stack.pop().unwrap(); // not empty: the condition has just seen the top
```

Three things to know:

- The `&` in `Some(&i)` copies the position. Without it `i` is a reference into the stack, and `stack.pop()` does not compile
  while that reference is still used.
- The test in the first form is the opposite one: you `break` when the item on top must stay. "Pop while smaller" becomes
  "stop when greater or equal". This is where the mistakes with equal values happen.
- A distance between two positions, `j - i`, is a `usize`. It is safe here, because `i` was pushed before `j`.
