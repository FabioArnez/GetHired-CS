// ldp06 · Books on Shelves
#include "gym.hpp"

int lowest_bookcase(const vector<pair<int, int>>& books, int width) {
    int n = ssize(books);
    vector<int> cost(n + 1, INT_MAX);
    cost[0] = 0;
    for (int i = 1; i <= n; ++i) {
        for (int j = 0; j < i; ++j) {  // every shelf j .. i - 1 is measured again from its first book
            int used = 0, tallest = 0;
            for (int b = j; b < i; ++b) {
                used += books[b].first;
                tallest = max(tallest, books[b].second);
            }
            if (used <= width) cost[i] = min(cost[i], cost[j] + tallest);
        }
    }
    return cost[n];
}
