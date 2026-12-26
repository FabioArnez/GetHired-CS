// lpy10 · Most Serious First, Then First Come
//
// An event is an `optional`: a pair (severity, name) when a patient arrives, and `nullopt` when the doctor is free.
#include "gym.hpp"

vector<string> call_order(const vector<optional<pair<int, string>>>& events) {
    // >>> SOLUTION
    // (severity, -arrival number, name): the largest tuple is on top and is called next.
    priority_queue<tuple<int, int, string>> waiting;
    vector<string> called;
    int arrivals = 0;
    for (const auto& event : events) {
        if (event) {
            // Among equal severities the earlier patient must be the larger tuple: the arrival number is negated.
            waiting.emplace(event->first, -arrivals, event->second);
            ++arrivals;
        } else if (!waiting.empty()) {  // nobody waiting: nothing to do
            called.push_back(get<2>(waiting.top()));
            waiting.pop();
        }
    }
    return called;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: each event is one push or one pop, O(log n). Total O(n log n) time, O(n) space.
// * The largest is on top, so the signs are the other way round than in Python: the severity goes in as it is, and the
//   arrival number is negated. With greater<> as the comparator you would push the same tuples as in Python.
// * Tuples compare from the left. No two arrival numbers are equal, so the names are never compared.
// * top() returns a const reference, so the name has to be copied out of it. A heap of (severity, -arrival) pairs, with
//   the names in a vector at index arrival, moves fewer bytes per step.
// * An optional counts as true when it holds a value, and event->first reads from the pair inside. Reading an empty one
//   with * or -> is undefined behaviour; value() throws.
// <<< HIDE
