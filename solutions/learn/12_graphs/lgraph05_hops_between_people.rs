// lgraph05 · Hops Between Two People

use std::collections::{HashMap, VecDeque};

pub fn hops(friends: &HashMap<String, Vec<String>>, a: &str, b: &str) -> i32 {
    let mut dist: HashMap<&str, i32> = HashMap::from([(a, 0)]); // 1. the start has distance 0 and waits in the queue
    let mut queue: VecDeque<&str> = VecDeque::from([a]);
    // 2. take a person from the front
    while let Some(person) = queue.pop_front() {
        // 3. stop at the goal: if this person is b, return the distance.
        // >>> SOLUTION
        if person == b {
            return dist[person];
        }
        // <<< SOLUTION
        for other in &friends[person] {
            // 4. a friend without a distance gets the person's distance plus 1 and joins the back of the queue.
            // >>> SOLUTION
            if !dist.contains_key(other.as_str()) {
                dist.insert(other, dist[person] + 1);
                queue.push_back(other);
            }
            // <<< SOLUTION
        }
    }
    // 5. the queue ran empty and b never came out of it.
    // >>> SOLUTION
    -1
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time on average, O(V) space.
// * dist and queue hold &str: they borrow the names from `friends` and copy no text. That works because `friends` is
//   not changed during the walk.
// * `other` is a &String. As an argument for a &str it is converted without help. A lookup needs `other.as_str()`,
//   because there the type of the key decides.
// * dist[person] panics for a missing key. Everybody in the queue has a distance, so it cannot happen here.
// * A Vec with remove(0) as a queue moves all the elements that stay. Use VecDeque and pop_front.
// <<< HIDE
