## In Rust

In Rust the signature already tells you much about the extra space. A function from `&[i32]` to `Vec<i32>` builds a
second vector. A function that takes `&mut [i32]` and returns nothing works on the caller's own elements.

```rust run like=predict1
fn doubled(nums: &[i32]) -> Vec<i32> {
    // O(n) extra space
    let mut out = Vec::new();
    for &x in nums {
        out.push(2 * x);
    }
    out
}

fn double_in_place(nums: &mut [i32]) {
    // O(1) extra space
    for x in nums {
        *x *= 2;
    }
}

fn main() {
    let mut a = vec![1, 2, 3];
    let b = doubled(&a);
    println!("{a:?} {b:?}");
    double_in_place(&mut a);
    println!("{a:?} {b:?}");
}
```

`push` is amortized O(1), as `append` is. `v.capacity()` tells you how many elements the current block can hold. When
you know the final size, `Vec::with_capacity(n)` asks for the whole block at once, and nothing is moved later. `collect`
does this by itself when the iterator knows its length.

The step budget is larger than in Python: count on 10^8 to 10^9 simple steps per second in a release build. So O(n²) is
still fine for n up to about 20,000. For n = 10^5 it is 10^10 steps, and that is too slow in Rust too.

Three things to know:

- `let nums = reversed;` inside a function gives a local name to another vector. The caller sees nothing of it. To
  change the caller's elements, write through the loan: `nums[i] = x` or `*x = ...`.
- Recursion itself uses memory: one frame for each waiting call. The main thread often has a stack of 8 MB, and a thread
  that you start has 2 MB. When it is full, the program is aborted: this is not a panic, and nothing can catch it.
- `Vec<i32>` needs 4 bytes per element and `Vec<bool>` 1 byte, so a million flags are 1 MB. `Vec<Option<i32>>` needs 8
  bytes per element, because the `Option` stores next to the number whether it is there.
