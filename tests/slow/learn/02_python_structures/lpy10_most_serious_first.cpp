// lpy10 · Most Serious First, Then First Come
#include "gym.hpp"

vector<string> call_order(const vector<optional<pair<int, string>>>& events) {
    vector<pair<int, string>> waiting;  // in order of arrival
    vector<string> called;
    for (const auto& event : events) {
        if (event) {
            waiting.push_back(*event);
        } else if (!waiting.empty()) {
            auto it = max_element(waiting.begin(), waiting.end(), [](const auto& p, const auto& q) { return p.first < q.first; });
            called.push_back(it->second);
            waiting.erase(it);
        }
    }
    return called;
}
