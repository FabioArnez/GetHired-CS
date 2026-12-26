// llab02 · Build a Hash Map
//
// All keys have one type here, `i64`, and all values are `i32`. The hash of a whole number is the number itself.
// `len(m)` is `len()` and `key in m` is `contains(key)`. For a missing key, `get` and `remove` return `None`; there is
// no `KeyError`. A bucket is a `Vec<(i64, i32)>`.
// Do not use the maps and sets of `std::collections`. In the tests, a word such as "pen" stands for a number.

pub struct HashMap {
    // >>> SOLUTION
    buckets: Vec<Vec<(i64, i32)>>,
    pairs: usize, // the number of pairs, so that len is O(1)
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl HashMap {
    // --- step 1
    pub fn new() -> Self {
        // >>> SOLUTION
        HashMap { buckets: vec![Vec::new(); 8], pairs: 0 }
        // <<< SOLUTION
    }

    pub fn len(&self) -> usize {
        // >>> SOLUTION
        self.pairs
        // <<< SOLUTION
    }

    // --- step 1 (and step 2: replace; step 4: growth)
    pub fn put(&mut self, key: i64, value: i32) {
        // >>> SOLUTION
        let b = self.index_of(key);
        if let Some(pair) = self.buckets[b].iter_mut().find(|pair| pair.0 == key) {
            pair.1 = value; // the key is there: replace, do not count
            return;
        }
        self.buckets[b].push((key, value));
        self.pairs += 1;
        if self.pairs * 4 > self.buckets.len() * 3 {
            self.grow(); // more than three quarters full
        }
        // <<< SOLUTION
    }

    // --- step 1 (and step 2: None)
    pub fn get(&self, key: i64) -> Option<i32> {
        // >>> SOLUTION
        let bucket = &self.buckets[self.index_of(key)];
        bucket.iter().find(|pair| pair.0 == key).map(|pair| pair.1)
        // <<< SOLUTION
    }

    // --- step 2
    pub fn contains(&self, key: i64) -> bool {
        // >>> SOLUTION
        self.get(key).is_some()
        // <<< SOLUTION
    }

    // --- step 3
    pub fn remove(&mut self, key: i64) -> Option<i32> {
        // >>> SOLUTION
        let b = self.index_of(key);
        let bucket = &mut self.buckets[b];
        let i = bucket.iter().position(|pair| pair.0 == key)?; // a missing key: return None
        self.pairs -= 1;
        Some(bucket.swap_remove(i).1) // the order inside a chain does not matter
        // <<< SOLUTION
    }

    // --- step 4
    pub fn bucket_count(&self) -> usize {
        // >>> SOLUTION
        self.buckets.len()
        // <<< SOLUTION
    }

    // --- step 5
    pub fn items(&self) -> Vec<(i64, i32)> {
        // >>> SOLUTION
        self.buckets.concat()
        // <<< SOLUTION
    }
    // >>> HIDE

    /// The one bucket in which `key` is, if it is in the map at all.
    fn index_of(&self, key: i64) -> usize {
        key.rem_euclid(self.buckets.len() as i64) as usize
    }

    /// Twice as many buckets. The bucket of a key depends on their number, so every pair is placed again.
    fn grow(&mut self) {
        let empty = vec![Vec::new(); 2 * self.buckets.len()];
        let old = std::mem::replace(&mut self.buckets, empty);
        for (key, value) in old.into_iter().flatten() {
            let b = self.index_of(key);
            self.buckets[b].push((key, value));
        }
    }
    // <<< HIDE
}

// >>> HIDE
// Notes
// -----
// Complexity: put, get, contains and remove are O(1) on average and O(n) if all keys share a bucket. put is amortized:
//   growing costs O(n), after 6, 12, 24, ... pairs. Memory: O(n).
// * -7 % 8 is -7 in Rust, and as usize it becomes a huge number. rem_euclid gives a remainder from 0 to 7.
// * The index is computed before the bucket is borrowed: self.buckets[self.index_of(key)].push(..) does not compile,
//   because self would be borrowed for changing and for reading at the same time.
// * std::mem::replace takes the old table out of self and leaves the new one there. Moving self.buckets out through
//   &mut self is not allowed otherwise.
// * For any type of key: struct HashMap<K, V> with impl<K: Hash + Eq, V>. get(&self, key: &K) returns Option<&V>,
//   because the map keeps the value. put moves the key and the value into the map.
// * std's HashMap has no chains. It keeps the pairs in one block (open addressing), and its hash function starts from
//   random numbers, so nobody can prepare keys that all collide.
// <<< HIDE
