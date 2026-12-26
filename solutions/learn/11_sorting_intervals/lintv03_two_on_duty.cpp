// lintv03 · At Least Two on Duty
//
// Each shift is a vector of two values, start and end. Times go up to 10^12: use `long long`. An event is a `pair` of
// a time and a change.
#include "gym.hpp"

long long time_with_two(const vector<vector<long long>>& shifts) {
    vector<pair<long long, int>> events;
    for (const auto& shift : shifts) {
        long long start = shift[0], end = shift[1];
        // 1. two events per shift: (time, change of the count)
        // >>> SOLUTION
        events.push_back({start, 1});
        events.push_back({end, -1});
        // <<< SOLUTION
    }
    sort(events.begin(), events.end());  // 2. sort the events by time
    int on_duty = 0;                     // 3. the running count
    long long total = 0;
    long long prev = 0;  // the time of the event before the current one
    for (auto [time, change] : events) {
        // 4. `on_duty` guards have been on duty since the event before this one. If that is at least two,
        //    the time since then counts.
        // >>> SOLUTION
        if (on_duty >= 2) total += time - prev;
        // <<< SOLUTION
        // 5. now apply this event, and remember its time for the next one.
        // >>> SOLUTION
        on_duty += change;
        prev = time;
        // <<< SOLUTION
    }
    return total;
}

// >>> HIDE
// Notes
// -----
// Complexity: 2n events, O(n log n) for the sort, O(n) for the walk, O(n) extra space.
// * A pair is compared by first, then by second. So at equal times the -1 comes before the +1 without a comparator.
//   Here the order does not matter, in other questions it does.
// * The local name time hides the C function time(). The compiler accepts it.
// * The other form: map<long long, int> change; change[start] += 1; change[end] -= 1; and a loop over the map, which
//   is sorted by time. Short to write, also O(n log n), but one node per time in memory.
// * events.reserve(2 * shifts.size()) avoids the moves while the vector grows.
// <<< HIDE
