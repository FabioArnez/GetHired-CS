// lpy13 · Cut a Stream into Commands
#include "gym.hpp"

vector<vector<int>> split_commands(const vector<int>& stream, const unordered_map<int, int>& sizes) {
    vector<vector<int>> commands;
    vector<int> rest = stream;
    while (!rest.empty()) {
        auto end = rest.begin() + 1 + sizes.at(rest[0]);
        commands.emplace_back(rest.begin(), end);
        rest.erase(rest.begin(), end);
    }
    return commands;
}
