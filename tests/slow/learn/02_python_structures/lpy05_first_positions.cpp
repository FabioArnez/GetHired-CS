// lpy05 · Where Does Each One First Appear?
#include "gym.hpp"

vector<int> first_positions(const vector<string>& items, const vector<string>& queries) {
    vector<int> answers;
    for (const string& query : queries) {
        auto it = find(items.begin(), items.end(), query);
        answers.push_back(it == items.end() ? -1 : it - items.begin());
    }
    return answers;
}
