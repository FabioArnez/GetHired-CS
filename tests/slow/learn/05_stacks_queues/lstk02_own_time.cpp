// lstk02 · The Time a Task Spends on Itself
#include "gym.hpp"

// Every end walks back to its start and adds up the tasks directly inside it on the way.
vector<pair<string, int>> own_times(const vector<tuple<string, string, int>>& log) {
    vector<pair<string, int>> result;
    for (int j = 0; j < ssize(log); ++j) {
        const auto& [kind, name, ended] = log[j];
        if (kind == "start") continue;
        int depth = 0, nested = 0;
        for (int i = j - 1;; --i) {
            const auto& [other, _, t] = log[i];
            if (other == "end") {
                if (depth++ == 0) nested += t;
            } else if (depth == 0) {
                result.push_back({name, ended - t - nested});
                break;
            } else if (--depth == 0) {
                nested -= t;
            }
        }
    }
    return result;
}
