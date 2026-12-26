// lgraph08 · Earliest Finishing Times
//
// `None` is `nullopt` here.
#include "gym.hpp"

optional<unordered_map<string, int>> earliest_finish(const unordered_map<string, int>& duration,
                                                     const vector<pair<string, string>>& before) {
    // >>> SOLUTION
    struct Task {
        vector<string> later;  // the tasks that wait for this one
        int indegree = 0;
        int start = 0;  // the latest finish seen so far among the tasks that this one waits for
    };
    unordered_map<string, Task> tasks;
    for (const auto& [first, later] : before) {  // the arrow first -> later
        tasks[first].later.push_back(later);
        ++tasks[later].indegree;  // 1. count the in-degrees while the arrows are built
    }
    queue<string> free;
    for (const auto& [t, days] : duration)
        if (tasks[t].indegree == 0) free.push(t);  // 2. collect what waits for nothing

    unordered_map<string, int> finish;
    while (!free.empty()) {
        string t = free.front();  // 3. take one: everything it waits for is finished, so its start is final
        free.pop();
        int end = tasks[t].start + duration.at(t);
        finish[t] = end;
        for (const string& name : tasks[t].later) {
            Task& next = tasks[name];
            next.start = max(next.start, end);  // on every arrow, not only on the one that frees the task
            if (--next.indegree == 0) free.push(name);  // 4. and 5. lower the count, collect what has become free
        }
    }
    if (finish.size() < duration.size()) return nullopt;  // fewer taken than exist: a cycle
    return finish;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(V + E) time on average, O(V + E) space.
// * One small struct for each task replaces three maps with the same keys. tasks[name] inserts a task with an empty
//   list and zeros when it is new, so tasks that appear in no pair need no extra line.
// * `Task& next` is a reference: without the & the loop would change a copy. References into an unordered_map stay
//   valid when other keys are inserted, unlike references into a vector.
// * duration is const, so it is read with at().
// * With 10^5 tasks in one chain, the total leaves the range of an int when the durations are above about 20,000. Use
//   long long then.
// <<< HIDE
