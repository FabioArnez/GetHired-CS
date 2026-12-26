// ldp10 · Sell From Either End
#include "gym.hpp"

int best_sale(const vector<int>& prices) {
    int n = ssize(prices);
    if (n == 0) return 0;
    // The week as a third index, although the stretch tells it: shorter[i][w] for the stretches of one length.
    vector<vector<int>> shorter(n + 1, vector<int>(n + 2));
    for (int length = 1; length <= n; ++length) {
        vector<vector<int>> current(n + 1, vector<int>(n + 2));
        for (int i = 0; i + length <= n; ++i)
            for (int week = 1; week <= n; ++week)
                current[i][week] = max(week * prices[i] + shorter[i + 1][week + 1],
                                       week * prices[i + length - 1] + shorter[i][week + 1]);
        shorter = current;
    }
    return shorter[0][1];
}
