// alg52 · Meeting Rooms II
#include "gym.hpp"

int min_meeting_rooms(const vector<vector<int>>& intervals) {
    vector<vector<int>> meetings = intervals;
    sort(meetings.begin(), meetings.end());
    vector<int> free_at;  // one entry per room
    for (const auto& meeting : meetings) {
        auto room = find_if(free_at.begin(), free_at.end(), [&](int end) { return end <= meeting[0]; });
        if (room == free_at.end()) free_at.push_back(meeting[1]);
        else *room = meeting[1];
    }
    return free_at.size();
}
