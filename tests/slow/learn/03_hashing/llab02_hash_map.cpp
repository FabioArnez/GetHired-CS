// llab02 · Build a Hash Map
#include "gym.hpp"

// It places every pair in the right bucket and grows, but it looks for a key in all the buckets.
class HashMap {
public:
    HashMap() : buckets(8) {}

    int size() const { return pairs; }

    void put(long long key, int value) {
        for (auto& bucket : buckets) {
            for (auto& [k, v] : bucket) {
                if (k == key) {
                    v = value;
                    return;
                }
            }
        }
        place({key, value});
        ++pairs;
        if (pairs * 4 > ssize(buckets) * 3) {
            auto old = items();
            buckets.assign(2 * buckets.size(), {});
            for (const auto& item : old) place(item);
        }
    }

    int get(long long key) const {
        for (const auto& bucket : buckets) {
            for (const auto& [k, v] : bucket) {
                if (k == key) return v;
            }
        }
        throw out_of_range("no such key");
    }

    bool contains(long long key) const {
        for (const auto& bucket : buckets) {
            for (const auto& [k, v] : bucket) {
                if (k == key) return true;
            }
        }
        return false;
    }

    int remove(long long key) {
        int value = get(key);
        for (auto& bucket : buckets) erase_if(bucket, [key](const auto& item) { return item.first == key; });
        --pairs;
        return value;
    }

    int bucket_count() const { return ssize(buckets); }

    vector<pair<long long, int>> items() const {
        vector<pair<long long, int>> result;
        for (const auto& bucket : buckets) result.insert(result.end(), bucket.begin(), bucket.end());
        return result;
    }

private:
    vector<vector<pair<long long, int>>> buckets;
    int pairs = 0;

    void place(pair<long long, int> item) { buckets[size_t(item.first) % buckets.size()].push_back(item); }
};
