// alg56 · Course Schedule: Cycles and Topological Order
#include "gym.hpp"

vector<int> find_order(int num_courses, const vector<vector<int>>& prerequisites) {
    vector<int> order;
    vector<bool> taken(num_courses);
    while (ssize(order) < num_courses) {
        vector<bool> blocked = taken;
        for (const auto& pair : prerequisites)
            if (!taken[pair[1]]) blocked[pair[0]] = true;
        auto free = find(blocked.begin(), blocked.end(), false);
        if (free == blocked.end()) return {};
        order.push_back(free - blocked.begin());
        taken[order.back()] = true;
    }
    return order;
}

bool can_finish(int num_courses, const vector<vector<int>>& prerequisites) {
    return !find_order(num_courses, prerequisites).empty();
}
