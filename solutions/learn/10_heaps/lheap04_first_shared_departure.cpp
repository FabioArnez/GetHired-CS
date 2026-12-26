// lheap04 · The First Shared Departure
//
// There is no `range` here: every timetable is a `vector<int>` of up to 10^6 minutes. `None` is `nullopt`. Write the
// heap with a `priority_queue`.
#include "gym.hpp"

optional<int> first_shared_departure(const vector<vector<int>>& timetables) {
    // >>> SOLUTION
    using Front = tuple<int, int, int>;  // one entry per line: (minute, line, position in that timetable)
    priority_queue<Front, vector<Front>, greater<>> heap;
    for (int line = 0; line < ssize(timetables); ++line) {
        if (!timetables[line].empty()) heap.push({timetables[line][0], line, 0});  // 1. the front of every source
    }
    optional<int> last;  // the minute that was handed over last
    while (!heap.empty()) {
        auto [minute, line, position] = heap.top();  // 2. hand over the smallest front
        heap.pop();
        if (minute == last) return minute;  // twice in a row: two different lines, because a line never repeats
        last = minute;
        if (position + 1 < ssize(timetables[line])) {
            heap.push({timetables[line][position + 1], line, position + 1});  // 3. the next item of the same source
        }
    }
    return nullopt;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O((k + m) log k) time if the answer is the m-th departure, O(k) space, however long the timetables are.
// * greater<> turns the priority_queue into a min-heap. The type then has to name the container as well, because the
//   comparison is the third parameter.
// * `auto [minute, line, position] = heap.top();` copies the entry. With `const auto&` the names would refer to an
//   entry that the next line destroys.
// * An optional<int> can be compared with an int directly: an empty one is equal to no number. That saves a start
//   value such as -1, which could be a real minute.
// * timetables goes in as a const reference. By value, the copy alone would read every timetable to its end.
// <<< HIDE
