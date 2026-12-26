// alg52 · Meeting Rooms II
#include "gym.hpp"

int min_meeting_rooms(const vector<vector<int>>& intervals) {
    // >>> SOLUTION
    vector<vector<int>> meetings = intervals;
    sort(meetings.begin(), meetings.end());  // in order of start time
    priority_queue<int, vector<int>, greater<int>> ends;  // min-heap: when the rooms in use become free
    for (const auto& meeting : meetings) {
        // <=: a room freed at time t can host a meeting that starts at t.
        if (!ends.empty() && ends.top() <= meeting[0]) ends.pop();  // reuse the room that is free first
        ends.push(meeting[1]);
    }
    // Rooms are never closed, only reused, so this is the number of rooms ever needed.
    return ends.size();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n log n) time (the sort and n heap operations), O(n) space.
// * vector has operator<, which compares element by element: sort needs no comparator for "by start, then by end".
// * && protects top(): on an empty priority_queue it is undefined behaviour.
// * Without a heap: copy the starts and the ends into two vector<int>, sort both, and walk them with two indices. Two
//   flat vectors of numbers sort much faster than a vector of vectors.
// * A map<int, int> of changes (++changes[start], --changes[end]) with a running sum is short to write. At equal
//   times the two changes land on the same key, which is right for half-open meetings.
// <<< HIDE
