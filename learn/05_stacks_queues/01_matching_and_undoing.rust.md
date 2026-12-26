## In Rust

A `Vec` is the stack: `push` pushes, `last()` reads the top, `pop()` removes it and returns an `Option`.

```rust run like=run2
fn expand(code: &str) -> String {
    let mut stack: Vec<(String, usize)> = Vec::new(); // what waits: (text before, repeats)
    let mut text = String::new();                     // the piece that is being built now
    let mut count = 1;
    for ch in code.chars() {                          // 1. walk the input once
        match ch {
            '0'..='9' => count = ch as usize - '0' as usize,
            '(' => {
                stack.push((text, count));            // 2. push what opens: the text waits
                text = String::new();
            }
            ')' => {
                let (before, times) = stack.pop().unwrap(); // 3. the closer pops what it needs ...
                text = before + &text.repeat(times);  //    ... and combines it with what it brings
            }
            _ => text.push(ch),
        }
    }
    text                                              // 4. a correct code leaves the stack empty
}

fn main() {
    println!("{}", expand("2(ab)c"));
    println!("{}", expand("2(a3(b))"));
}
```

Three things to know:

- `pop()` returns `None` on an empty stack. `unwrap()` is right only when the input is known to be correct. Otherwise take
  the empty case into the answer: `let Some(top) = stack.pop() else { return false };`.
- `stack.push((text, count))` moves the text onto the stack without a copy. `text` needs a new value before it is used
  again, and the compiler reminds you if you forget it. `std::mem::take(&mut text)` does both steps in one.
- To change the entry on top without popping it, use `last_mut()`: `if let Some(top) = stack.last_mut() { *top += 1; }`.
