// ldp05 · The Best-Paid Bookings
#include "gym.hpp"

vector<int> best_bookings(const vector<tuple<int, int, int>>& bookings) {
    int n = ssize(bookings);
    vector<int> best(n), answer;
    vector<vector<int>> chosen(n);  // the whole choice in every cell, copied at every improvement
    int most = 0;
    for (int i = 0; i < n; ++i) {
        auto [start, end, fee] = bookings[i];
        best[i] = fee;
        chosen[i] = {i};
        for (int j = 0; j < i; ++j) {
            if (get<1>(bookings[j]) <= start && best[j] + fee > best[i]) {
                best[i] = best[j] + fee;
                chosen[i] = chosen[j];
                chosen[i].push_back(i);
            }
        }
        if (best[i] > most) {
            most = best[i];
            answer = chosen[i];
        }
    }
    return answer;
}
