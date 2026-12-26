// alg61 · Word Ladder
#include "gym.hpp"

int ladder_length(const string& begin_word, const string& end_word, const vector<string>& word_list) {
    auto one_apart = [](const string& a, const string& b) {
        int differences = 0;
        for (size_t i = 0; i < a.size(); ++i) differences += a[i] != b[i];
        return differences == 1;
    };
    vector<bool> reached(word_list.size());
    queue<pair<string, int>> todo;
    todo.emplace(begin_word, 1);
    while (!todo.empty()) {
        auto [word, length] = todo.front();
        todo.pop();
        if (word == end_word) return length;
        for (size_t i = 0; i < word_list.size(); ++i) {
            if (reached[i] || !one_apart(word, word_list[i])) continue;
            reached[i] = true;
            todo.emplace(word_list[i], length + 1);
        }
    }
    return 0;
}
