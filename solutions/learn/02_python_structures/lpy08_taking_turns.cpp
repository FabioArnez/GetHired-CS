// lpy08 · Taking Turns Until Done
#include "gym.hpp"

vector<int> finish_order(const vector<int>& work, int turn) {
    // >>> SOLUTION
    queue<pair<int, int>> line;  // (job index, minutes left); the job that has waited longest is at the front
    for (int job = 0; job < ssize(work); ++job) line.push({job, work[job]});
    vector<int> done;
    while (!line.empty()) {
        auto [job, left] = line.front();  // a copy: the pair itself is gone after pop
        line.pop();                       // O(1). Erasing the front of a vector would shift the whole line
        if (left <= turn) done.push_back(job);
        else line.push({job, left - turn});  // not finished: back of the line
    }
    return done;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) per turn, so O(T) time for T turns in total, and O(n) space for the line.
// * pop returns nothing. Read front() first, and copy it: `auto& [job, left]` would refer to an element that pop has
//   destroyed.
// * queue is a thin cover over deque with front, back, push and pop only. A deque does the same with push_back and
//   pop_front, and you can also loop over it and use an index.
// * front() and pop() on an empty queue are undefined behaviour. The loop condition is the check.
// * vector has no pop_front, because it would be O(n). v.erase(v.begin()) is that slow operation.
// <<< HIDE
