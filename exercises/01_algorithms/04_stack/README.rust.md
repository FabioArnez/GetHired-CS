```rust
pub fn valid_brackets(s: &str) -> bool {
    let mut stack = vec![];
    for ch in s.chars() {
        let opener = match ch {
            ')' => '(',
            ']' => '[',
            '}' => '{',
            _ => {
                stack.push(ch);              // push indices instead of chars when you must know WHERE
                continue;
            }
        };
        if stack.pop() != Some(opener) {     // None: the stack was empty, so there is no opener
            return false;
        }
    }
    stack.is_empty()                         // leftovers were never closed
}
```

```rust
pub fn days_until_warmer(a: &[i32]) -> Vec<usize> {
    let mut ans = vec![0; a.len()];          // or vec![-1; n] with i32: "no greater element"
    let mut stack: Vec<usize> = vec![];      // indices still waiting; their values are non-increasing
    for (i, &x) in a.iter().enumerate() {
        while let Some(&j) = stack.last() {
            if x <= a[j] {
                break;
            }
            stack.pop();
            ans[j] = i - j;                  // or x, or i: whatever the problem wants
        }
        stack.push(i);
    }
    ans
}
```
