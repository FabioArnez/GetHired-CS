// lbs05 · Market Stalls Far Apart
#include "gym.hpp"

int widest_spacing(const vector<int>& spots, int k) {
    auto can_place = [&](int gap) {
        int placed = 1, last = spots[0];
        for (int s : spots) {
            if (s - last >= gap) {
                ++placed;
                last = s;
            }
        }
        return placed >= k;
    };
    int gap = 1;
    while (can_place(gap + 1)) ++gap;
    return gap;
}
