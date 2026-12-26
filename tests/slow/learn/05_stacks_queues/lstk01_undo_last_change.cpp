// lstk01 · Undo the Last Change
#include "gym.hpp"

// Every undo walks back to the most recent change that is not crossed out.
unordered_map<string, int> apply_commands(const unordered_map<string, int>& settings,
                                          const vector<tuple<string, string, int>>& commands) {
    struct Change { string key; int old; bool crossed; };
    unordered_map<string, int> current = settings;
    vector<Change> changes;
    for (const auto& [kind, key, value] : commands) {
        if (kind == "set") {
            changes.push_back({key, current[key], false});
            current[key] = value;
            continue;
        }
        for (int i = ssize(changes) - 1; i >= 0; --i) {
            if (changes[i].crossed) continue;
            changes[i].crossed = true;
            current[changes[i].key] = changes[i].old;
            break;
        }
    }
    return current;
}
