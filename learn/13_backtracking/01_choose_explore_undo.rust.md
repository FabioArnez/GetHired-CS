## In Rust

The search of the trace, with the parts 2 and 3. A closure cannot call itself, so `extend` is a function of its own. The
path and the result are lent to it with `&mut`.

```rust run like=trace1
fn sums(n: i32) -> Vec<Vec<i32>> {
    let mut result = vec![];
    let mut path = vec![]; // ONE vector for the whole search
    extend(n, &mut path, &mut result);
    result
}

/// `left` is what the parts still have to add up to.
fn extend(left: i32, path: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
    if left == 0 {
        result.push(path.clone()); // the path is complete: record a copy of it
        return;
    }
    for part in [2, 3] {
        if part <= left {
            path.push(part); // choose
            extend(left - part, path, result); // explore
            path.pop(); // undo
        }
    }
}

fn main() {
    println!("{:?}", sums(6));
}
```

When the search needs many things, a struct keeps the list of parameters short:

```rust
struct Search {
    path: Vec<i32>,
    result: Vec<Vec<i32>>,
}

impl Search {
    fn extend(&mut self, left: i32) {
        // self.path.push(..), self.extend(..), self.path.pop()
    }
}
```

Three things to know:

- `result.push(path)` does not compile: the function has only borrowed the path and cannot give it away. So the bug of
  the lesson, a result full of empty lists, is found by the compiler.
- Inside `extend`, `path` is a `&mut Vec<i32>` already. Hand it on as `path`, without another `&mut`. The call borrows
  it for a moment, and afterwards you can use it again.
- `path.pop()` returns the removed value as an `Option`. You may ignore it here.
