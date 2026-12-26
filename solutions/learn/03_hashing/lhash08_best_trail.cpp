// lhash08 · The Best Treasure Trail
//
// Both maps are `const`, so `points[c]` does not compile: `[]` may insert. Read with `points.at(c)` or `find`.
#include "gym.hpp"

int best_trail(const unordered_map<string, int>& points, const unordered_map<string, string>& leads_to) {
    // >>> SOLUTION
    unordered_set<string> has_previous;  // 1. collect the successors
    for (const auto& [from, to] : leads_to) has_previous.insert(to);

    optional<int> best;  // not 0: every trail may have a negative score
    for (const auto& [first, value] : points) {  // points, not leads_to: a clue without a link is a trail of one
        if (has_previous.contains(first)) continue;  // 2. skip what is not a start
        int total = value;
        // 3. walk from the start to the end
        for (auto it = leads_to.find(first); it != leads_to.end(); it = leads_to.find(it->second)) {
            total += points.at(it->second);
        }
        if (!best || total > *best) best = total;
    }
    return *best;  // there is at least one clue, so there is at least one trail
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time on average for n clues, O(n) space.
// * The iterator is the walk: it points at the link that is followed now, and find(it->second) looks for the next one.
//   No string is copied on the way.
// * int best = INT_MIN is the other usual start value. It works too, because no score is smaller.
// * at throws out_of_range for a missing key, while find returns end(). Here every clue has points, so at never throws.
// * A score is a sum of up to n values. With points of up to 10^9 it would need long long.
// <<< HIDE
