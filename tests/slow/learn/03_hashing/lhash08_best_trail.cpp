// lhash08 · The Best Treasure Trail
#include "gym.hpp"

int best_trail(const unordered_map<string, int>& points, const unordered_map<string, string>& leads_to) {
    optional<int> best;
    for (const auto& [first, value] : points) {
        bool has_previous = false;
        for (const auto& [from, to] : leads_to) has_previous = has_previous || to == first;
        if (has_previous) continue;
        string clue = first;
        int total = value;
        while (leads_to.contains(clue)) {
            clue = leads_to.at(clue);
            total += points.at(clue);
        }
        if (!best || total > *best) best = total;
    }
    return *best;
}
