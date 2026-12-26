// llab02 · Build a Hash Map
//
// All keys have one type here, `long long`, and all values are `int`. The hash of a whole number is the number itself.
// `len(m)` is `size()` and `key in m` is `contains(key)`. For a missing key, `get` and `remove` throw
// `out_of_range("no such key")`, as `at` of the standard map does. A bucket is a `vector<pair<long long, int>>`.
// Do not use `map`, `set`, `unordered_map` or `unordered_set`. In the tests, a word such as "pen" stands for a number.
#include "gym.hpp"

class HashMap {
public:
    // --- step 1
    HashMap() {
        // >>> SOLUTION
        buckets.resize(8);  // eight empty vectors, each with its own memory
        // <<< SOLUTION
    }

    int size() const {
        // >>> SOLUTION
        return pairs;
        // <<< SOLUTION
    }

    // --- step 1 (and step 2: replace; step 4: growth)
    void put(long long key, int value) {
        // >>> SOLUTION
        for (auto& [k, v] : buckets[index_of(key)]) {
            if (k == key) {
                v = value;  // the key is there: replace, do not count
                return;
            }
        }
        buckets[index_of(key)].push_back({key, value});
        ++pairs;
        if (pairs * 4 > ssize(buckets) * 3) grow();  // more than three quarters full
        // <<< SOLUTION
    }

    // --- step 1 (and step 2: out_of_range)
    int get(long long key) const {
        // >>> SOLUTION
        for (const auto& [k, v] : buckets[index_of(key)]) {
            if (k == key) return v;
        }
        throw out_of_range("no such key");
        // <<< SOLUTION
    }

    // --- step 2
    bool contains(long long key) const {
        // >>> SOLUTION
        for (const auto& [k, v] : buckets[index_of(key)]) {
            if (k == key) return true;
        }
        return false;
        // <<< SOLUTION
    }

    // --- step 3
    int remove(long long key) {
        // >>> SOLUTION
        auto& bucket = buckets[index_of(key)];
        for (auto it = bucket.begin(); it != bucket.end(); ++it) {
            if (it->first == key) {
                int value = it->second;  // read it before erase: afterwards the iterator is not valid
                bucket.erase(it);        // the chain is short, so this shift is cheap
                --pairs;
                return value;
            }
        }
        throw out_of_range("no such key");
        // <<< SOLUTION
    }

    // --- step 4
    int bucket_count() const {
        // >>> SOLUTION
        return ssize(buckets);
        // <<< SOLUTION
    }

    // --- step 5
    vector<pair<long long, int>> items() const {
        // >>> SOLUTION
        vector<pair<long long, int>> result;
        for (const auto& bucket : buckets) result.insert(result.end(), bucket.begin(), bucket.end());
        return result;
        // <<< SOLUTION
    }

private:
    // >>> SOLUTION
    vector<vector<pair<long long, int>>> buckets;
    int pairs = 0;  // the number of pairs, so that size is O(1)
    // === STUB
    // // TODO: the state you need
    // <<< SOLUTION
    // >>> HIDE

    // The one bucket in which `key` is, if it is in the map at all.
    size_t index_of(long long key) const { return hash<long long>{}(key) % buckets.size(); }

    // Twice as many buckets. The bucket of a key depends on their number, so every pair is placed again.
    void grow() {
        vector<vector<pair<long long, int>>> old(2 * buckets.size());
        swap(old, buckets);  // now `buckets` is the new empty table and `old` the full one
        for (const auto& bucket : old) {
            for (const auto& item : bucket) buckets[index_of(item.first)].push_back(item);
        }
    }
    // <<< HIDE
};

// >>> HIDE
// Notes
// -----
// Complexity: put, get, contains and remove are O(1) on average and O(n) if all keys share a bucket. put is amortised:
//   growing costs O(n), after 6, 12, 24, ... pairs. Memory: O(n).
// * hash<long long>{}(key) returns a size_t, which is never negative, so % gives a valid index for negative keys too.
//   key % 8 on a signed number does not: -7 % 8 is -7 in C++.
// * unordered_map is built in the same way, with chains, because the standard promises that references to its elements
//   stay valid when it grows. It grows when there is more than one pair per bucket (max_load_factor() is 1).
// * As a template this is template <class K, class V, class Hash = hash<K>> class HashMap. For a key type of your own
//   you write the hash function and ==. Equal keys must have equal hashes.
// * A get that returns optional<int> does not need an exception. at and find of the standard map are the two styles.
// <<< HIDE
