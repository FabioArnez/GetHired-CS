## In Rust

Python's list is a `Vec` in Rust: one block of numbered slots with spare room at the end. The costs are the same. What
differs is a second name: `let b = a;` moves the vector, and `a` cannot be used any more. To have two ways to the same
vector, lend it. To have two vectors, clone it.

```rust run like=predict1
fn main() {
    let mut a = vec![1, 2, 3];
    let c = a.clone(); // a copy with its own block: O(n)
    a.push(4);
    a[0] = 9;
    let b = &a; // a loan: a second way to the same vector
    println!("{a:?} {b:?} {c:?}");
}
```

| Python | Rust | cost |
|---|---|---|
| `nums.append(x)` | `v.push(x)` | O(1), amortized |
| `nums.pop()` | `v.pop()`, an `Option` | O(1) |
| `nums.insert(0, x)`, `nums.pop(0)` | `v.insert(0, x)`, `v.remove(0)` | O(n) |
| `x in nums` | `v.contains(&x)` | O(n) |
| `nums[a:b]` | `&v[a..b]`, a view, or `v[a..b].to_vec()`, a copy | O(1), or O(b - a) |

The trap of the lesson, removing while the loop runs, does not compile:

```rust fails E0502
let mut nums = vec![1, 2, 2, 3];
for (i, x) in nums.iter().enumerate() {
    if *x == 2 {
        nums.remove(i); // the loop still has a loan of nums
    }
}
```

`nums.retain(|&x| x != 2)` does the job in one pass, O(n) for all of them together.

Three things to know:

- `pop` returns `None` for an empty vector, but `remove(i)`, `insert(i, x)` and `v[i]` panic for a bad index. `v.get(i)`
  returns an `Option`.
- An index is a `usize`. There is no `v[-1]`: the last element is `v.last()`, again an `Option`.
- For a parameter prefer `&[T]` to `&Vec<T>`. It also accepts arrays and parts of a vector.
