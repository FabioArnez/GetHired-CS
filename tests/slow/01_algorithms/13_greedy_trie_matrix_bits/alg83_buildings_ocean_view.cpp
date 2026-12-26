// alg83 · Buildings With an Ocean View
#include "gym.hpp"

vector<int> ocean_view(const vector<int>& heights) {
    vector<int> out;
    for (int i = 0; i < ssize(heights); ++i) {
        bool view = true;
        for (int j = i + 1; j < ssize(heights) && view; ++j) view = heights[j] < heights[i];
        if (view) out.push_back(i);
    }
    return out;
}
