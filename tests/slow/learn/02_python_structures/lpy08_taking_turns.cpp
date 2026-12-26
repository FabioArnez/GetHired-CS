// lpy08 · Taking Turns Until Done
#include "gym.hpp"

vector<int> finish_order(const vector<int>& work, int turn) {
    vector<pair<int, int>> line;
    for (int job = 0; job < ssize(work); ++job) line.push_back({job, work[job]});
    vector<int> done;
    while (!line.empty()) {
        auto [job, left] = line.front();
        line.erase(line.begin());
        if (left <= turn) done.push_back(job);
        else line.push_back({job, left - turn});
    }
    return done;
}
