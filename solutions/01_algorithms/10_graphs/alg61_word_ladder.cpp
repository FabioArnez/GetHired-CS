// alg61 · Word Ladder
#include "gym.hpp"

int ladder_length(const string& begin_word, const string& end_word, const vector<string>& word_list) {
    // >>> SOLUTION
    // "h*t" -> the indices of hot, hit, ...: words with a common pattern are one substitution apart.
    unordered_map<string, vector<int>> buckets;
    for (int i = 0; i < ssize(word_list); ++i) {
        string pattern = word_list[i];
        for (char& ch : pattern) {
            char letter = exchange(ch, '*');
            buckets[pattern].push_back(i);
            ch = letter;
        }
    }

    vector<bool> reached(word_list.size());
    queue<pair<string, int>> todo;  // (word, number of words in the ladder that ends with it)
    todo.emplace(begin_word, 1);
    while (!todo.empty()) {
        auto [word, length] = std::move(todo.front());
        todo.pop();
        if (word == end_word) return length;  // never true if end_word is not in the list
        for (char& ch : word) {
            char letter = exchange(ch, '*');
            // After this, every word of the bucket is reached: take it out of the map, so it is read only once.
            if (auto bucket = buckets.extract(word)) {
                for (int i : bucket.mapped()) {
                    if (reached[i]) continue;
                    reached[i] = true;  // mark when pushing
                    todo.emplace(word_list[i], length + 1);
                }
            }
            ch = letter;
        }
    }
    return 0;
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(N * L^2) time and space for N words of length L.
// * for (char& ch : word) with a change and a restore needs no new string per pattern. exchange writes a value and
//   returns the old one.
// * extract (C++17) removes an entry and hands it over with its contents, in one lookup. If the key is missing, the
//   result is empty.
// * A reference to buckets[p] stays valid while other keys are inserted: a rehash of an unordered_map makes iterators
//   invalid, but not references. A reference into a vector does not survive a push_back that makes it grow.
// * The other standard solution: an unordered_set of the unvisited words, and for each position all 26 letters. It is
//   shorter, and erase(word) returns 1 if the word was there: test and mark in one step.
// * Words this short fit into the string object itself (small string optimisation), so copies need no allocation.
// <<< HIDE
