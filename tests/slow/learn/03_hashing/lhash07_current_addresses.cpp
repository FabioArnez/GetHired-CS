// lhash07 · Where Did the Page Go?
#include "gym.hpp"

unordered_map<string, string> current_addresses(const unordered_map<string, string>& moved_to) {
    unordered_map<string, string> result;
    for (const auto& [first, next] : moved_to) {
        bool has_previous = false;
        for (const auto& [from, to] : moved_to) has_previous = has_previous || to == first;
        if (has_previous) continue;
        string address = first;
        while (moved_to.contains(address)) address = moved_to.at(address);
        result[first] = address;
    }
    return result;
}
