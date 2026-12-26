## In C++

A `string` is close to a `vector<char>`: it owns its characters, and you can change them in place. A `char` is a small
integer, so letters need no `ord` and no `chr`.

```cpp run like=predict3
int main() {
    string word = "bad";
    vector<int> positions;
    int sum = 0;
    for (char ch : word) {
        positions.push_back(ch - 'a');  // 'a' to 'z' stand next to each other: 0 to 25
        sum += ch - 'a';
    }
    cout << show(positions) << " " << char('a' + sum) << " " << char('0' + 7) << "\n";
}
```

A Python tuple is a `pair` or a `tuple`. Both can be unpacked, and both compare from the left:

```cpp
pair<int, string> job{2, "send"};
auto [priority, name] = job;                      // two new variables
bool first = job < pair<int, string>{2, "wait"};  // true: 2 == 2, then "send" < "wait"
```

| Python | C++ | cost |
|---|---|---|
| `s += c` | `s += c` | O(1), amortized |
| `s[a:b]` | `s.substr(a, b - a)`: a start and a **length** | O(b - a) |
| `s.find(t)`, -1 if absent | `s.find(t)`, `string::npos` if absent | O(n * m) at worst |
| `int(s)`, `str(n)` | `stoi(s)`, `to_string(n)` | O(length) |

Three things to know:

- `'a' + 1` is the `int` 98, and printing it shows 98. Convert back with `char('a' + 1)`, or store it in a `char`.
- `"ab" < "b"` compares two addresses and not two texts, because a literal is not a `string`. `"ab" + "c"` does not even
  compile. Make one side a `string`: `string("ab") + "c"`.
- `t = s` copies the text, O(n). Pass a string that you only read as `const string&` or `string_view`. A `string_view`
  owns nothing, so it must not live longer than the text.
