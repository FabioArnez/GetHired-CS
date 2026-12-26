## In Rust

The lab has the same five steps. To keep the struct small, its keys are `i64` and its values are `i32`. In an interview
you would say that it is generic, and declare it like this:

```rust
use std::hash::Hash;

pub struct HashMap<K, V> {
    buckets: Vec<Vec<(K, V)>>, // the map owns the buckets, a bucket owns its pairs
    pairs: usize,
}

impl<K: Hash + Eq, V> HashMap<K, V> {
    // the methods: the key type must have a hash and an exact ==
}
```

The vectors free their memory when the map goes out of scope, so there is nothing to write for that. `put` takes the key and
the value and becomes their owner. In the generic version, `get` would lend the value: it returns `Option<&V>`.

`std::collections::HashMap` is built differently. It has no chains: a key that finds its place taken goes on to another
place in the same block of memory (open addressing). Its hash function starts from random numbers. That is why the order of
its keys changes from run to run, and why nobody can prepare keys that all collide.

Four things to know:

- `%` keeps the sign of the number on its left: `-7 % 8` is -7, and `-7 as usize` is a huge number. `rem_euclid` gives the
  remainder that Python gives: `(-7i64).rem_euclid(8)` is 1.
- `self.buckets[self.index_of(key)].push(..)` does not compile if `index_of` is a method of the map: `self` is borrowed for a
  change and for reading at the same time. Compute the index first and store it in a variable.
- To walk over the old buckets while you fill new ones, take the old ones out of `self` first, with `std::mem::take` or
  `std::mem::replace`.
- `vec![Vec::new(); 8]` clones the empty vector, so these are eight separate buckets. The trap of `[[]] * 8` in Python
  does not exist here.
