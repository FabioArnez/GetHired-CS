// lgraph05 · Hops Between Two People
#include "gym.hpp"

int hops(const unordered_map<string, vector<string>>& friends, const string& a, const string& b) {
    unordered_set<string> met = {a};
    queue<vector<string>> waiting;  // the whole chain of people waits in the queue, and is copied at every step
    waiting.push({a});
    while (!waiting.empty()) {
        vector<string> chain = waiting.front();
        waiting.pop();
        if (chain.back() == b) return static_cast<int>(chain.size()) - 1;
        for (const string& other : friends.at(chain.back())) {
            if (met.insert(other).second) {
                vector<string> longer = chain;
                longer.push_back(other);
                waiting.push(longer);
            }
        }
    }
    return -1;
}
