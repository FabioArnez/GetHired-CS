## In Rust

There are two types of text. A `String` owns its characters and can grow. A `&str` is a view of a text that somebody
else owns. Both hold UTF-8, so a character can take more than one byte. If the text has only plain letters, work with
bytes: a `u8` is a number, and `b'a'` is the byte of the letter a.

```rust run like=predict3
fn main() {
    let word = "bad";
    let positions: Vec<u8> = word.bytes().map(|b| b - b'a').collect(); // 0 to 25
    let sum: u8 = positions.iter().sum();
    println!("{positions:?} {} {}", (b'a' + sum) as char, (b'0' + 7) as char);
}
```

A tuple works as in Python: it can be unpacked, and it compares from the left.

```rust
let job = (2, "send");
let (priority, name) = job;     // two new variables; job.0 and job.1 also work
let first = job < (2, "wait");  // true: 2 == 2, then "send" < "wait"
```

| Python | Rust | cost |
|---|---|---|
| `s += c`, `s += t` | `s.push(c)`, `s.push_str(t)` | O(1) per byte, amortised |
| `s[a:b]` | `&s[a..b]`: positions in **bytes**, a view | O(1) |
| `s.split(",")`, `",".join(parts)` | `s.split(',')`, an iterator; `parts.join(",")` | O(n) |
| `int(s)`, `str(n)` | `s.parse::<i32>()`, a `Result`; `n.to_string()` | O(length) |

Three things to know:

- `s[i]` does not compile. Use `s.as_bytes()[i]` for plain letters, or make a `Vec<char>` first. `s.chars().nth(i)`
  walks from the start: O(i).
- `s.len()` counts bytes, not characters. `&s[a..b]` panics if a cut falls inside a character.
- `a + &b` takes over the `String` a and appends to it. Afterwards `a` cannot be used. `format!("{a}{b}")` leaves both
  as they are.
