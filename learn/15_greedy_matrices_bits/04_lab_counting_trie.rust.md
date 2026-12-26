## In Rust

`Node` is a struct with three fields, and it is given. `CountingTrie` is a `pub struct` with two private fields, the
root and the number of nodes, and the methods stand in its `impl` block. `#[derive(Default)]` on `Node` gives you
`Node::default()`: no children, and both numbers 0.

**Who owns the memory.** A node owns its children: they lie in its `BTreeMap<char, Node>`. When a child is removed
from the map and nobody keeps it, the child and everything below it are freed. To walk, use a reference: `&Node` to
ask, `&mut Node` to change.

The number of nodes, counted without a trie:

```rust run
use std::collections::BTreeSet;

fn main() {
    let words = ["car", "card", "care", "cat", "do"];
    let mut prefixes = BTreeSet::new();
    for word in words {
        for end in 1..=word.len() {
            prefixes.insert(&word[..end]);
        }
    }
    let letters: usize = words.iter().map(|word| word.len()).sum();
    println!("{} {}", prefixes.len() + 1, letters);
}
```

**What the library offers.** There is no trie. The nearest tool is a sorted `BTreeSet` or `BTreeMap`, where the words
with one prefix stand next to each other:

```rust
use std::collections::BTreeSet;

let words = BTreeSet::from(["car", "card", "care", "cat", "do"]);
for word in words.range("car"..).take_while(|word| word.starts_with("car")) {
    print!("{word} "); // car card care
}
```

Four things to know:

- `children[&ch]` panics when the letter is missing. `get(&ch)` returns an `Option`, and `?` in a helper that returns
  `Option<&Node>` ends the walk there.
- A walk with `&mut` goes down only. The borrow of the parent ends when the variable moves on to the child, so you
  cannot come back up: decide at the parent whether a child has to go.
- A struct cannot contain itself directly, its size would have no end. A map or a `Vec` in between is enough, because
  it keeps its content on the heap. `Option<Node>` needs a `Box`.
- `add` returns a `bool`, since Rust has no exceptions. A library of your own would rather return a `Result` with an
  error type.
