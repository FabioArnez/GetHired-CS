// lintv03 · At Least Two on Duty
#include "gym.hpp"

long long time_with_two(const vector<vector<long long>>& shifts) {
    vector<pair<long long, long long>> all;
    vector<long long> times;
    for (const auto& s : shifts) {
        all.push_back({s[0], s[1]});
        times.push_back(s[0]);
        times.push_back(s[1]);
    }
    sort(times.begin(), times.end());
    long long total = 0;
    for (size_t k = 0; k + 1 < times.size(); ++k) {  // count the shifts again for every stretch between two times
        int on_duty = 0;
        for (auto [start, end] : all) on_duty += start <= times[k] && times[k] < end;
        if (on_duty >= 2) total += times[k + 1] - times[k];
    }
    return total;
}
