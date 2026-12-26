+++
id = "rust2"
title = "Option, match and numbers"
minutes = 40
tier = "core"
requires = ["rust1"]
leads_to = ["alg14", "alg91"]
summary = "Handle 'there may be nothing' with Option, take values apart with match, and avoid panics from usize and overflow."
+++

**After this lesson you can** return `Option` instead of a magic number, take it apart in one line, and avoid the two
panics that surprise people most: subtracting from a `usize` and overflow.

## Start with a guess

::: predict
What does this program print?

```rust
fn main() {
    let nums = [4, 8, 15];
    println!("{:?} {:?}", nums.first(), nums.get(7));
}
```

`first` and `get` return an `Option`: `Some(value)` when there is one, `None` when there is not. `nums[7]` would stop the
program instead: "index out of bounds".
:::

## Option

`Option<T>` is either `Some(x)` or `None`. There is no null in Rust, so the type tells you where "nothing" is possible,
and the compiler makes you deal with it. The usual ways to do that:

```rust run
fn describe(found: Option<usize>) -> String {
    match found {
        Some(0) => "at the front".to_string(),
        Some(i) => format!("at index {i}"),
        None => "not there".to_string(),
    }
}

fn main() {
    let nums = [4, 8, 15];
    println!("{}", describe(nums.iter().position(|&x| x == 15)));

    if let Some(x) = nums.last() {
        println!("the last one is {x}"); // runs only when there is one
    }
    let Some(max) = nums.iter().max() else { return }; // or leave the function
    let large = nums.iter().copied().find(|&x| x > 99).unwrap_or(-1); // or use a default
    println!("max {max}, large {large}");
}
```

- `match` must cover every case. The compiler lists the ones you forgot.
- `?` after an `Option` means "if this is `None`, return `None` from the function".
- `unwrap()` says "I am sure there is a value" and panics if you are wrong. Use it only where you can say why.

::: quiz
A function returns the position of the first negative number: `fn first_negative(nums: &[i32]) -> Option<usize>`. What
is the shortest correct body?

- [ ] `nums.iter().position(|&x| x < 0).unwrap()` :: What happens when no number is negative? And which type comes out of `unwrap`?
- [x] `nums.iter().position(|&x| x < 0)` :: Yes. `position` returns exactly this `Option<usize>`.
- [ ] `nums.iter().find(|&&x| x < 0)` :: `find` returns the element, not its position.
- [ ] `nums.iter().filter(|&&x| x < 0)` :: This is an iterator over all negative numbers. It has not even started to run.
:::

## Numbers

| type | range | used for |
|---|---|---|
| `i32` | about ±2.1 * 10^9 | values, unless the problem says more |
| `i64` | about ±9.2 * 10^18 | sums and products of many or large values |
| `usize` | 0 to 1.8 * 10^19, never negative | lengths and indices: `v[i]` accepts only this type |

Rust never converts between them silently. Write `x as i64`, or `i64::from(x)` when nothing can be lost. `as` to a smaller
type cuts off what does not fit, without a word.

::: predict
What does this program print?

```rust
fn main() {
    let big: i32 = 300;
    let debt: i32 = -1;
    println!("{} {} {}", big as u8, debt as u8, debt as i64);
}
```

`u8` has 8 bits, values 0 to 255. Of 300 the lowest 8 bits remain: 300 - 256 = 44. The bits of -1 are all ones, which
is 255 as an unsigned number. To a larger signed type, -1 stays -1.
:::

**Overflow** panics in a debug build and wraps around silently in a release build (`cargo run --release`). The gym
always panics. When you expect overflow, say what you want: `checked_add` gives an `Option`, `wrapping_add` wraps,
`saturating_add` stops at the largest value.

### The trap of `len() - 1`

`len()` is a `usize`, and a `usize` cannot go below 0. On an empty vector, `v.len() - 1` panics: "attempt to subtract with
overflow".

::: quiz
`nums: &[i32]` may be empty. Which loop visits every pair of neighbours and never panics?

- [ ] `for i in 0..nums.len() - 1 { ... nums[i], nums[i + 1] ... }` :: What is `nums.len() - 1` for an empty slice?
- [ ] `for i in 0..=nums.len() { ... nums[i], nums[i + 1] ... }` :: Look at the last two values of `i`.
- [x] `for pair in nums.windows(2) { ... pair[0], pair[1] ... }` :: Yes. With fewer than two elements there is no window, and the loop does not run.
- [ ] `for i in 0..(nums.len() - 1).max(0) { ... }` :: The subtraction happens first, and that is where it panics. `max` comes too late.
:::

Other safe forms: `for i in 1..nums.len()` with `nums[i - 1]`, or `nums.len().saturating_sub(1)`, which stops at 0. For an
index that moves to the left and may leave the array, use `i32` or `i64` and convert when you access: `nums[i as usize]`.

Division cuts towards zero: `-7 / 2` is -3 and `-7 % 2` is -1. For a remainder that is never negative, use
`x.rem_euclid(m)`.

## Text

`String` owns its text, `&str` borrows a part of one. Text is stored as UTF-8: a letter such as `é` takes two bytes.
Therefore `s[0]` does not compile.

| you want | write |
|---|---|
| to index into ASCII text | `let b = s.as_bytes();` then `b[i]`, compared with `b'a'` |
| the characters one by one | `for c in s.chars()` |
| to index into any text | `let chars: Vec<char> = s.chars().collect();` |
| to build a text | `let mut out = String::new(); out.push(c); out.push_str("ab");` |

`s.len()` counts bytes, `s.chars().count()` counts characters.

::: predict
What does this program print?

```rust
fn main() {
    let word = "banana";
    let bytes = word.as_bytes();
    let same = bytes.windows(2).filter(|w| w[0] == w[1]).count();
    println!("{} {} {}", same, bytes[1] - b'a', (b'a' + 2) as char);
}
```

No two neighbours of `banana` are equal. A byte is a number, so `b'a' - b'a'` is 0, and two letters after `a` comes `c`.
:::

## Your turn

::: exercise lrust03 complete
Return an `Option`, and let the caller decide what "nothing" means.
:::

::: exercise lrust04 write
Neighbours again, in a list that may be too short to have any.
:::

::: explain
Rust has no null. What does a function gain when it returns `Option<usize>` instead of `-1` for "not found"?
---
The type says that there may be no answer, so nobody can forget it: the caller has to take the `Option` apart before
using the number. With `-1` the compiler sees an ordinary number, and a caller who forgets the check uses it as an
index or in a sum. The index can also keep its natural type `usize`, which has no -1.
:::
