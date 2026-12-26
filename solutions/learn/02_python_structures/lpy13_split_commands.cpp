// lpy13 · Cut a Stream into Commands
//
// `sizes` is const, and `[]` does not compile on a const map, because it may insert. Read with `sizes.at(kind)`.
#include "gym.hpp"

vector<vector<int>> split_commands(const vector<int>& stream, const unordered_map<int, int>& sizes) {
    vector<vector<int>> commands;
    int i = 0;  // the first kind stands at position 0
    while (i < ssize(stream)) {
        int kind = stream[i];  // 1. read the kind
        // 2. take the whole command, the kind and its numbers, and append it to `commands`.
        // >>> SOLUTION
        int end = i + 1 + sizes.at(kind);
        commands.emplace_back(stream.begin() + i, stream.begin() + end);
        // <<< SOLUTION
        // 3. jump to the next kind.
        // >>> SOLUTION
        i = end;
        // <<< SOLUTION
    }
    return commands;
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and O(n) space for n integers: every integer is copied once, and `i` only moves forwards.
// * emplace_back passes its arguments to the constructor of the new element. Here that is vector<int>(first, last), a
//   copy of the range [first, last).
// * In a damaged stream `end` may lie behind the end of the vector. Python's slice is then too short, and here it is
//   undefined behaviour. A careful reader checks end <= ssize(stream) first.
// * at throws out_of_range for an unknown kind.
// * span<const int>(stream).subspan(i, n) is a view of the command and copies nothing (from <span>, C++20). It is only
//   valid as long as the stream lives and does not change its size.
// <<< HIDE
