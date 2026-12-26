// alg30 · Random Pick with Weight
//
// `random` replaces the `rng` object: call `(self.random)()` for the next number in [0, 1), once per pick.

pub struct WeightedPicker {
    random: Box<dyn FnMut() -> f64>,
    // >>> SOLUTION
    prefix: Vec<i64>, // prefix[i] = weights[0] + ... + weights[i]
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
}

impl WeightedPicker {
    pub fn new(weights: &[i32], random: Box<dyn FnMut() -> f64>) -> Self {
        // >>> SOLUTION
        let mut total = 0;
        let prefix = weights
            .iter()
            .map(|&w| {
                total += i64::from(w);
                total
            })
            .collect();
        WeightedPicker { random, prefix }
        // === STUB
        // // TODO: precompute whatever pick() needs
        // todo!()
        // <<< SOLUTION
    }

    pub fn pick(&mut self) -> usize {
        // >>> SOLUTION
        let total = *self.prefix.last().unwrap() as f64;
        let x = (self.random)() * total; // a uniform point on [0, W)
        // First i with prefix[i] > x. An index of weight 0 has an empty interval, so it is never chosen.
        self.prefix.partition_point(|&p| p as f64 <= x)
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) to build, O(log n) per pick, O(n) memory.
// * partition_point returns the first index where the condition turns false: a binary search for any condition that
//   is true on a front part and false on the rest.
// * A closure field is called as (self.random)(); self.random() would look for a method of that name.
// * Box<dyn FnMut()> holds any closure that may change its own state, such as a random generator. pick therefore needs
//   &mut self. With a type parameter R: FnMut() -> f64 the call would be resolved at compile time.
// * The standard library has no random numbers; the crate rand has, including WeightedIndex.
// <<< HIDE
