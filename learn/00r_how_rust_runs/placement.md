::: quiz
What is wrong with this Rust code?

```rust fails E0382
let a = vec![1, 2, 3];
let b = a;
println!("{}", a.len());
```

- [ ] Nothing, it prints 3 :: That would be true for numbers, which are copied. A vector is moved.
- [x] The vector moved to `b`, so `a` cannot be used any more :: Yes. `let b = &a;` or `let b = a.clone();` would keep `a` usable.
- [ ] `b` is never used, and that is an error :: That is only a warning.
- [ ] `a` must be declared with `mut` :: Nothing here changes the vector.
:::

::: predict
What does this Rust program print?

```rust
fn main() {
    let mut v = vec![1, 2, 3];
    for x in v.iter_mut() {
        *x += 1;
    }
    println!("{v:?} {:?}", v.get(5));
}
```

`iter_mut` lends the elements themselves, so the vector changes. `get` returns an `Option`, and there is no element 5.
:::

::: quiz
Which line counts a word in a `HashMap<String, i32>` called `count`, whether or not the word is already there?

- [ ] `count[&word] += 1;` :: This panics for a missing word, and indexing a map only lends its value to read.
- [ ] `count.get(&word) += 1;` :: `get` returns an `Option` that you can only read.
- [x] `*count.entry(word).or_insert(0) += 1;` :: Yes: find or create the entry, then change the number behind the reference.
- [ ] `count.insert(word, 1);` :: This replaces the old number with 1 every time.
:::
