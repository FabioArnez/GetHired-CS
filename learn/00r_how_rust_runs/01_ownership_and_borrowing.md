+++
id = "rust1"
title = "Ownership and borrowing"
minutes = 40
tier = "core"
requires = []
leads_to = ["alg79"]
summary = "Know who owns a value, when to lend it with & or &mut, and what the compiler refuses and why."
+++

**After this lesson you can** choose between `Vec<i32>`, `&[i32]` and `&mut Vec<i32>` for a parameter, and repair the two
errors that Rust beginners meet most: "value used after move" and "already borrowed".

## Start with a guess

::: predict
What does this program print?

```rust
fn main() {
    let mut a = vec![1, 2, 3];
    let b = a.clone();
    let c = &mut a;
    c.push(4);
    println!("{a:?} {b:?}");
}
```

`clone` makes a second vector with its own elements. `&mut a` does not: `c` is a loan of `a` itself, so the 4 ends up in
`a`. After its last use the loan is over, and `a` can be printed again.
:::

`{a:?}` prints a value in its debug form. It works for vectors, maps, options and pairs, and it is the quickest way to
look at your data in an interview.

## One owner

Every value has exactly one owner: the variable, field or container that holds it. When the owner goes away, the value
is freed. Assigning a vector, or passing it to a function, **moves** it: the new place owns it, and the old name can
no longer be used.

```rust fails E0382
let a = vec![1, 2, 3];
let b = a;            // the vector moves to b
println!("{a:?}");    // error[E0382]: borrow of moved value: `a`
```

A move is cheap: the pointer, the length and the capacity are copied, never the elements. `a.clone()` copies the
elements too: n steps for n elements.

Small values such as `i32`, `usize`, `bool`, `char`, and pairs of them, are `Copy`: they are copied instead of moved, and the old
name stays valid.

::: quiz
`fn total(nums: Vec<i32>) -> i32` adds up a vector. After `let t = total(nums);`, what can the caller do with `nums`?

- [ ] Everything, because `total` only read it :: What the body does makes no difference. Look at the type of the parameter.
- [x] Nothing: the vector moved into the function and was freed at its end :: Right. A function that only reads should take `&[i32]`, and the caller keeps the vector.
- [ ] It can read `nums`, but not change it :: That would describe a loan with `&`. This parameter has no `&`.
- [ ] `nums` is now empty :: The name is not empty, it is unusable: the compiler refuses any use of it.
:::

## Borrowing

A **reference** lends a value without giving it away. There are two kinds:

- `&x`: a shared loan. Read only. There can be many at a time.
- `&mut x`: an exclusive loan. Read and change. While it exists, nobody else may touch the value.

```rust run
fn total(nums: &[i32]) -> i32 {
    nums.iter().sum()
}

fn double_all(nums: &mut [i32]) {
    for x in nums.iter_mut() {
        *x *= 2; // x is a reference to an element; *x is the element
    }
}

fn main() {
    let mut nums = vec![1, 2, 3];
    double_all(&mut nums);
    println!("{} {nums:?}", total(&nums));
}
```

Which type for a parameter?

| the function | parameter | the caller writes |
|---|---|---|
| only reads | `nums: &[i32]`, `s: &str` | `f(&nums)` |
| changes elements | `nums: &mut [i32]` | `f(&mut nums)` |
| also changes the length | `nums: &mut Vec<i32>` | `f(&mut nums)` |
| keeps the value, or needs a version of its own | `nums: Vec<i32>` | `f(nums)` |

`&[i32]` is a **slice**: a view of some elements in a row, of a vector, an array or a part of them (`&nums[1..3]`). It
copies nothing.

## What the compiler refuses

While a shared loan is in use, the value cannot change:

```rust fails E0502
let mut v = vec![1, 2, 3];
let first = &v[0];
v.push(4);              // error[E0502]: cannot borrow `v` as mutable
println!("{first}");    // ... because `first` is still used here
```

The rule prevents a real bug. `push` may move all elements to a larger block of memory, and `first` would then point at
memory that was given back. In C++ this program compiles.

Three ways out, in the order to try them: copy the value (`let first = v[0];`), finish with the loan before you change
anything, or keep an index instead of a reference.

::: quiz
Which version compiles and adds the first element at the end of the vector `v` (`let mut v = vec![7, 8];`)?

- [ ] `let first = &v[0]; v.push(*first);` :: The loan `first` is used in the same line in which `v` changes.
- [x] `let first = v[0]; v.push(first);` :: Yes. `i32` is copied, so there is no loan left when `push` runs.
- [ ] `let first = &mut v[0]; v.push(*first);` :: An exclusive loan is stricter still: nobody else may use `v` while it is alive.
- [ ] `let first = v; v.push(first[0]);` :: `let first = v;` moves the vector. `v` cannot be used after it.
:::

## Loops

`for` follows the same rules. What stands after `in` decides whether you lend the elements or give them away.

| loop | `x` is | afterwards |
|---|---|---|
| `for x in &v` | `&i32`, to read | `v` is still yours |
| `for x in &mut v` | `&mut i32`, to change | `v` is still yours, changed |
| `for x in v` | `i32`, the element itself | `v` is gone |

A frequent form is `for &x in &v`: the pattern `&x` takes the number out of the reference, so `x` is a plain `i32`.

::: predict
What does this program print?

```rust
fn main() {
    let mut v = vec![1, 2, 3];
    for mut x in v.clone() {
        x += 10;
        v.push(x);
    }
    for x in &mut v {
        *x += 1;
    }
    println!("{v:?}");
}
```

The first loop owns a clone, so `v` is free to grow meanwhile. Its `x` is a copy: only the pushed values are seen in
`v`. The second loop changes the elements of `v` themselves.
:::

Without the `clone`, the first loop would not compile: you cannot push to a vector while you walk through it.

## Your turn

::: exercise lrust01 complete
The function changes the caller's elements. Mind what your loop variable is.
:::

::: exercise lrust02 write
The function reads borrowed words and returns a word of its own. Decide what you compare and what you clone.
:::

::: explain
Why does Rust refuse `v.push(4)` while a reference to `v[0]` is still in use? Say what could go wrong if it did not.
---
`push` may need more room and then moves all elements to a new block of memory. The reference would still point at the
old block, which has been freed, and reading it would give garbage or crash. Rust allows either many readers or one
writer at a time, so this cannot happen in a program that compiles.
:::

## The Python you will meet in this course

The lessons after this module show their ideas with short Python programs, and you will be able to read them with
this table.

| Python | Rust |
|---|---|
| `def f(nums):` and indentation | `fn`; the indented lines are its body, without braces |
| `nums = [4, 7]`, `nums.append(1)`, `len(nums)` | `vec![4, 7]`, `push`, `len` |
| `for x in nums:` | `for &x in &nums` |
| `for i in range(n):` / `range(a, b)` | `for i in 0..n` / `a..b` |
| `for i, x in enumerate(nums):` | `for (i, &x) in nums.iter().enumerate()` |
| `nums[-1]`, `nums[1:3]` | the last element; a copy of the elements 1 and 2 |
| `seen = set()`, `x in seen` | `HashSet`, `contains` |
| `count = {}`, `count[x] = 1`, `count.get(x, 0)` | `HashMap`; the last one gives 0 when `x` is missing |
| `a, b = b, a` | `(a, b) = (b, a)`, or `swap` |
| `x // 2`, `x ** 2` | division rounded down, power |
| `None`, `True`, `and`, `or`, `not` | `None`, `true`, `&&`, `\|\|`, `!` |
| `[x * 2 for x in nums if x > 0]` | `filter`, `map`, `collect` |

One difference matters for this lesson: in Python `b = a` neither moves nor copies a list. Both names refer to the same
one, and either may change it.
