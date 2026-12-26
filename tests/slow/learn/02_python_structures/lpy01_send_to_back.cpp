// lpy01 · Send One Value to the Back
#include "gym.hpp"

vector<int> send_to_back(const vector<int>& items, int value) {
    vector<int> result = items;
    for (int left = count(items.begin(), items.end(), value); left > 0; --left) {
        result.erase(find(result.begin(), result.end(), value));
        result.push_back(value);
    }
    return result;
}
