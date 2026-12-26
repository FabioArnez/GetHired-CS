// lgraph05 · Hops Between Two People
//
// `friends` is const, so `friends[person]` does not compile. `friends.at(person)` reads the list of a person.
#include "gym.hpp"

int hops(const unordered_map<string, vector<string>>& friends, const string& a, const string& b) {
    unordered_map<string, int> dist = {{a, 0}};  // 1. the start has distance 0 and waits in the queue
    queue<string> waiting;
    waiting.push(a);
    while (!waiting.empty()) {
        string person = waiting.front();  // 2. take a person from the front
        waiting.pop();
        // 3. stop at the goal: if this person is b, return the distance.
        // >>> SOLUTION
        if (person == b) return dist[person];
        // <<< SOLUTION
        for (const string& other : friends.at(person)) {
            // 4. a friend without a distance gets the person's distance plus 1 and joins the back of the queue.
            // >>> SOLUTION
            if (!dist.contains(other)) {
                dist[other] = dist[person] + 1;
                waiting.push(other);
            }
            // <<< SOLUTION
        }
    }
    // 5. the queue ran empty and b never came out of it.
    // >>> SOLUTION
    return -1;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time on average, O(V) space.
// * `string person = waiting.front()` must be a copy. A `const string&` would refer to an element that pop() destroys
//   in the next line.
// * `if (dist[other] == 0)` in place of contains looks shorter, but it inserts every person who is asked for, and the
//   start has the distance 0 as well.
// * `friend` is a keyword in C++, so the loop variable needs another name than in Python.
// * Strings are hashed and copied at every step. When speed counts, number the people first, and walk over a
//   vector<vector<int>>.
// <<< HIDE
