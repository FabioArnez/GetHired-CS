// lstk04 · The Span of a Price
#include "gym.hpp"

vector<int> price_spans(const vector<int>& prices) {
    vector<int> spans;
    for (int j = 0; j < ssize(prices); ++j) {
        int i = j;
        while (i >= 0 && prices[i] <= prices[j]) --i;
        spans.push_back(j - i);
    }
    return spans;
}
