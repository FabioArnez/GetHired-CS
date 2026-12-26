## In Rust

A `struct` holds the fields and an `impl` block the methods. There is no `__init__`: by custom, a function `new` returns
the finished object. A method takes `&self` if it only reads and `&mut self` if it changes something.

```rust run
struct Tally {
    count: usize,
    last: String,
}

impl Tally {
    fn new() -> Self {
        Tally { count: 0, last: String::new() }
    }

    fn add(&mut self, label: &str) {
        self.count += 1;
        self.last = label.to_string();
    }

    fn undo(&mut self) -> Result<(), String> {
        if self.count == 0 {
            return Err("nothing to undo".to_string()); // refuse: the caller gets the reason
        }
        self.count -= 1;
        Ok(())
    }

    fn len(&self) -> usize {
        self.count
    }
}

fn main() {
    let mut t = Tally::new();
    t.add("bus");
    t.add("tram");
    println!("{} {} {}", t.len(), t.count, t.last);
    let mut u = Tally::new(); // a second object, with fields of its own
    println!("{} {}", u.len(), t.len());
    if let Err(why) = u.undo() {
        println!("refused: {why}");
    }
}
```

The class you build is `Vec` in small. There `append` is called `push`, `delete` is `remove`, and `capacity()` has the
same name.

Four things to know for the lab:

- The object owns its block, a `Box<[i32]>`. When you put a new block into the field, the old one is freed at once.
- The errors follow `Vec`: `get` and `pop` return an `Option`, and the other methods panic for a bad index. `assert!`
  with a message is the usual way to do that.
- The block checks an index against its own length, the capacity. A spare slot passes that check, so the check against
  the number of values is yours.
- A `usize` cannot go below 0. A loop that counts down is safest as a range: `for j in (a..b).rev()`.
