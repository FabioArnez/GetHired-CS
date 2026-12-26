// lheap05 · The Cut-off When Places Come and Go
#include "gym.hpp"

vector<optional<int>> cutoffs(const vector<string>& events) {
    vector<int> scores;
    int places = 0;
    vector<optional<int>> notes;
    for (const string& event : events) {
        if (event == "+") ++places;
        else if (event == "-") --places;
        else scores.push_back(stoi(event));
        sort(scores.begin(), scores.end(), greater<>());  // sorts all the scores again after every event
        int inside = min<int>(places, scores.size());
        if (inside == 0) notes.push_back(nullopt);
        else notes.push_back(scores[inside - 1]);
    }
    return notes;
}
