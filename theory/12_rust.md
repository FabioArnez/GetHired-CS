# Rust: does it compile, and what does it print?

Small programs, each with one idea that costs people time in an interview. Say whether it compiles, then what it prints or why it is refused, and only then look.
The number in brackets is the compiler's name for the error: `rustc --explain E0382` tells you more. Overflow is checked, as in the gym and in every debug build.

## Ownership

### Q1. Two names for one vector. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let a = vec![1, 2, 3];
    let b = a;
    println!("{} {}", a.len(), b.len());
}
```

<details><summary>Answer</summary>

**It does not compile** (E0382).

A vector has one owner. `let b = a` moves it, and `a` can no longer be used. Borrow with `let b = &a` when `b` only looks, or pay for a copy with `a.clone()`.

</details>

### Q2. Two names for one number. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let a = 5;
    let mut b = a;
    b += 1;
    println!("{a} {b}");
}
```

<details><summary>Answer</summary>

**It prints** `5 6`

Integers, floats, `bool`, `char` and shared references are `Copy`: assigning them copies the value and leaves the old name usable. A type that owns memory, such as `Vec` or `String`, never is.

</details>

### Q3. Using a vector after a loop over it. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let xs = vec![1, 2, 3];
    let mut total = 0;
    for x in xs {
        total += x;
    }
    println!("{} {}", total, xs.len());
}
```

<details><summary>Answer</summary>

**It does not compile** (E0382).

`for x in xs` consumes the vector. `for x in &xs` borrows it and gives `&i32`; `for x in &mut xs` lets you change the elements.

</details>

### Q4. Taking a word out of a vector. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let words = vec![String::from("tea"), String::from("milk")];
    let first = words[0];
    println!("{first}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0507).

Moving the `String` out would leave a hole in the vector. Borrow it (`&words[0]`), clone it, or take it out properly with `swap_remove(0)`, `pop()` or `std::mem::take(&mut words[0])`.

</details>

### Q5. Adding to a string. Does it compile, and what does it print? `[deep]`

```rust
fn main() {
    let a = String::from("ab");
    let b = a + "cd";
    println!("{a} {b}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0382).

`+` takes the left string by value and grows it, so `a` has moved. `format!("{a}cd")` keeps both. In a loop, use one `String` and `push_str`.

</details>

### Q6. Taking the value out of an `Option`. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let mut a = Some(3);
    let b = a.take();
    println!("{a:?} {b:?}");
}
```

<details><summary>Answer</summary>

**It prints** `None Some(3)`

`take` moves the value out and leaves `None` behind. It is the tool for links in lists and trees: `let next = node.next.take();` detaches the rest without breaking the rules of ownership.

</details>

## Borrowing

### Q7. Holding on to the first element. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let mut xs = vec![1, 2, 3];
    let first = &xs[0];
    xs.push(4);
    println!("{first}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0502).

`push` needs the vector for itself, and `first` still borrows it, since it is printed afterwards. The rule prevents a real bug: `push` may move the elements to a new block. Copy the number (`let first = xs[0];`) or keep the index.

</details>

### Q8. Printing the first element, then pushing. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let mut xs = vec![1, 2, 3];
    let first = &xs[0];
    print!("{first} ");
    xs.push(4);
    println!("{}", xs.len());
}
```

<details><summary>Answer</summary>

**It prints** `1 4`

A borrow lasts until its last use, not until the end of the block. After `print!` nobody uses `first`, so `push` has the vector for itself.

</details>

### Q9. Swapping two elements through references. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let mut xs = vec![1, 2];
    let a = &mut xs[0];
    let b = &mut xs[1];
    std::mem::swap(a, b);
    println!("{xs:?}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0499).

The compiler does not look at the indexes: each `&mut xs[i]` borrows the whole vector, and there can be only one at a time. Use `xs.swap(0, 1)`, or `split_at_mut` for two separate parts.

</details>

### Q10. Comparing the elements of a borrowed vector. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let xs = vec![1, 2, 3];
    let mut n = 0;
    for x in &xs {
        if x > 1 {
            n += 1;
        }
    }
    println!("{n}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0308).

`x` is a `&i32`, and a reference is not compared with a number. Write `*x > 1`, or take the reference apart in the pattern: `for &x in &xs`.

</details>

### Q11. The longer of two texts. Does it compile, and what does it print? `[deep]`

```rust
fn longer(a: &str, b: &str) -> &str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    println!("{}", longer("tea", "milk"));
}
```

<details><summary>Answer</summary>

**It does not compile** (E0106).

The result borrows from one of the two arguments, and the signature has to say from which. `fn longer<'a>(a: &'a str, b: &'a str) -> &'a str` says that it lives no longer than either. With a single reference as input, the compiler fills this in by itself.

</details>

### Q12. Changing a cell twice. Does it compile, and what does it print? `[deep]`

```rust
use std::cell::RefCell;

fn main() {
    let x = RefCell::new(1);
    let a = x.borrow_mut();
    let b = x.borrow_mut();
    println!("{} {}", a, b);
}
```

<details><summary>Answer</summary>

**It panics.**

A `RefCell` keeps the rules of borrowing, but checks them while the program runs: a second `borrow_mut` during the first one stops it. With `Rc<RefCell<Node>>`, keep each borrow as short as one statement.

</details>

## Numbers and indexes

### Q13. The last index of an empty vector. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let xs: Vec<i32> = Vec::new();
    let last = xs.len() - 1;
    println!("{last}");
}
```

<details><summary>Answer</summary>

**It panics.**

`len()` is a `usize`, which has no negative values: "attempt to subtract with overflow". A release build would wrap around instead. Check `is_empty()` first, write `i + 1 < xs.len()`, or use `checked_sub`.

</details>

### Q14. An index of type `i32`. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let xs = vec![10, 20, 30];
    let i: i32 = 1;
    println!("{}", xs[i]);
}
```

<details><summary>Answer</summary>

**It does not compile** (E0277).

Only `usize`, and ranges of it, can index a vector. Convert with `xs[i as usize]`. When an index may fall below zero, as on a grid, compute with `i32`, check the bounds, and convert last.

</details>

### Q15. A square as an `i64`. Does it compile, and what does it print? `[core]`

```rust
fn square(n: i32) -> i64 {
    (n * n) as i64
}

fn main() {
    println!("{}", square(100_000));
}
```

<details><summary>Answer</summary>

**It panics.**

The product is computed as an `i32` and overflows before the conversion. Widen first: `n as i64 * n as i64`. If wrapping is what you want, as in a hash, say so with `wrapping_mul`.

</details>

### Q16. Remainders of a negative number. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let n: i32 = -7;
    println!("{} {} {}", n / 2, n % 2, n.rem_euclid(2));
}
```

<details><summary>Answer</summary>

**It prints** `-3 -1 1`

Division rounds towards zero and `%` keeps the sign of the left side. `rem_euclid` is never negative, as Python's `%` with a positive divisor, so it is the one for an index that goes round a ring.

</details>

### Q17. Sorting numbers with a fraction. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let mut xs: Vec<f64> = vec![2.5, 1.5];
    xs.sort();
    println!("{xs:?}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0277).

`sort` needs a total order, and `f64` has none, because NaN compares with nothing. Use `xs.sort_by(|a, b| a.total_cmp(b))`; the type has to be written somewhere, as here, or the compiler does not find the method. For the same reason an `f64` cannot go into a `BinaryHeap` or be a key of a map.

</details>

## Collections and text

### Q18. Reading a key that is not in the map. Does it compile, and what does it print? `[core]`

```rust
use std::collections::HashMap;

fn main() {
    let prices = HashMap::from([("tea", 3)]);
    println!("{}", prices["milk"]);
}
```

<details><summary>Answer</summary>

**It panics.**

Indexing a map promises that the key is there. `prices.get("milk")` gives an `Option`, and `prices.get("milk").copied().unwrap_or(0)` a default.

</details>

### Q19. Counting letters. Does it compile, and what does it print? `[core]`

```rust
use std::collections::HashMap;

fn main() {
    let mut count = HashMap::new();
    for c in "banana".chars() {
        *count.entry(c).or_insert(0) += 1;
    }
    println!("{} {}", count[&'a'], count.len());
}
```

<details><summary>Answer</summary>

**It prints** `3 3`

`entry` looks the key up once and `or_insert` returns a `&mut` to the value, which the `*` reaches through. This is the idiom for counting and, with `or_insert_with(Vec::new).push(x)`, for grouping.

</details>

### Q20. The first value out of a heap. Does it compile, and what does it print? `[core]`

```rust
use std::collections::BinaryHeap;

fn main() {
    let mut heap = BinaryHeap::from(vec![3, 5, 1]);
    println!("{:?}", heap.pop());
}
```

<details><summary>Answer</summary>

**It prints** `Some(5)`

The largest value comes first, the opposite of Python's `heapq`. Wrap the values in `std::cmp::Reverse` for the smallest first: `heap.push(Reverse((dist, node)))`.

</details>

### Q21. The first letter of a string. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let s = String::from("tea");
    println!("{}", s[0]);
}
```

<details><summary>Answer</summary>

**It does not compile** (E0277).

A string is stored as UTF-8, where a letter takes one to four bytes, so an index would be misleading. Use `s.as_bytes()[0]` for plain ASCII, `s.chars().next()` for one letter, or `let cs: Vec<char> = s.chars().collect();` when you need many.

</details>

### Q22. The length of a text with an accent. Does it compile, and what does it print? `[deep]`

```rust
fn main() {
    let s = "caf\u{e9}";
    println!("{} {}", s.len(), s.chars().count());
}
```

<details><summary>Answer</summary>

**It prints** `5 4`

`len()` counts bytes, and the last letter takes two. `&s[0..4]` would panic, because it cuts that letter in half.

</details>

## Types and functions

### Q23. A match on two of three cases. Does it compile, and what does it print? `[core]`

```rust
use std::cmp::Ordering;

fn main() {
    let word = match 3.cmp(&5) {
        Ordering::Less => "smaller",
        Ordering::Greater => "larger",
    };
    println!("{word}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0004).

A `match` has to cover every case, and `Equal` is missing, even though it cannot happen here. Add it, or a last arm `_ => ...`. Binary search with these three arms cannot forget one.

</details>

### Q24. Setting a variable again. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let x = 5;
    let x = x * 2;
    x = x + 1;
    println!("{x}");
}
```

<details><summary>Answer</summary>

**It does not compile** (E0384).

The second `let` is fine: it makes a new variable with the same name. The third line changes a variable that is not `mut`. Write `let mut x` for a value that changes.

</details>

### Q25. A list node. Does it compile, and what does it print? `[core]`

```rust
struct Node {
    val: i32,
    next: Option<Node>,
}

fn main() {
    let n = Node { val: 1, next: None };
    println!("{} {}", n.val, n.next.is_none());
}
```

<details><summary>Answer</summary>

**It does not compile** (E0072).

A `Node` that contains a `Node` would have no finite size. `Option<Box<Node>>` keeps the next one elsewhere in memory behind a pointer of known size, and an `Option` of a `Box` takes no more room than the pointer.

</details>

### Q26. A closure that calls itself. Does it compile, and what does it print? `[core]`

```rust
fn main() {
    let fact = |n: u64| if n < 2 { 1 } else { n * fact(n - 1) };
    println!("{}", fact(5));
}
```

<details><summary>Answer</summary>

**It does not compile** (E0425).

The name `fact` does not exist until the closure is finished. Write a `fn` inside `main` and hand it what it needs as parameters, for example `memo: &mut HashMap<u64, u64>`. A nested `fn` cannot see the variables around it.

</details>

### Q27. A closure that counts. Does it compile, and what does it print? `[deep]`

```rust
fn main() {
    let mut n = 0;
    let mut count = || n += 1;
    count();
    count();
    println!("{n}");
}
```

<details><summary>Answer</summary>

**It prints** `2`

The closure borrows `n` mutably, so it has to be `mut` itself, and the borrow ends after its last call. Printing `n` between the two calls would not compile (E0502).

</details>
