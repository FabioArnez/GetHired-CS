// lpy02 · Chain of Command
#include "gym.hpp"

vector<int> chain_of_command(const vector<int>& boss, int start) {
    vector<int> chain;
    for (int person = start; person != -1; person = boss[person]) chain.insert(chain.begin(), person);
    return chain;
}
