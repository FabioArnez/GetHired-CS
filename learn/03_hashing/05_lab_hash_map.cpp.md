## In C++

The lab has the same five steps. To keep the class small, its keys are `long long` and its values are `int`. In an
interview you would say that it is a template, and declare it like this:

```cpp part
template <class K, class V>
class HashMap {
    vector<vector<pair<K, V>>> buckets;  // the map owns the buckets, a bucket owns its pairs
    ...
};
```

The vectors free their memory themselves, so the class needs no destructor and can be copied. Chains made of nodes and raw
pointers would need a destructor, and a copy constructor and an assignment as well.

`hash<K>{}(key)` is the counterpart of `hash(key)`. It returns a `size_t`, and for whole numbers it is usually the number
itself. For a type of your own you write the hash function, and equal keys must get equal hashes.

The standard library calls this class `unordered_map`. It uses chains too, and you can look inside:

```cpp run
int main() {
    unordered_map<int, string> m;
    for (int key : {9, 17, 11, 22}) m[key] = "x";
    cout << m.size() << " pairs in " << m.bucket_count() << " buckets\n";
    cout << "at most " << m.max_load_factor() << " pair per bucket on average\n";
}
```

Four things to know:

- `%` keeps the sign of the number on its left: `-7 % 8` is -7, not 1. As an index that is outside the vector. The result
  of `hash` has no sign, so take the remainder of the hash and not of the key.
- `for (auto pair : bucket)` copies each pair. A new value stored in the copy is lost. Write `auto&` to change a pair.
- Growing replaces the vector of buckets. A reference to a bucket that you took before is not valid afterwards.
- If you know the number of pairs, `m.reserve(n)` on an `unordered_map` makes room once and avoids the growing.
