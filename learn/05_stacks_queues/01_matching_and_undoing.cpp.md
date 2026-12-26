## In C++

A `vector` is a good stack: `push_back` pushes, `back()` reads the top, `pop_back()` removes it. The standard library also
has `stack<T>` with `push`, `top()` and `pop()`.

```cpp run like=run2
string expand(const string& code) {
    vector<pair<string, int>> stack;        // what waits: (text before the group, repeats)
    string text;                            // the piece that is being built now
    int count = 1;
    for (char ch : code) {                  // 1. walk the input once
        if (isdigit(ch)) {
            count = ch - '0';
        } else if (ch == '(') {
            stack.push_back({text, count});  // 2. push what opens: the unfinished text waits
            text = "";
        } else if (ch == ')') {
            auto [before, times] = stack.back();  // 3. the closer pops what it needs ...
            stack.pop_back();
            for (int i = 0; i < times; ++i) before += text;
            text = before;                  //    ... and combines it with what it brings
        } else {
            text += ch;
        }
    }
    return text;                            // 4. a correct code leaves the stack empty
}

int main() {
    cout << expand("2(ab)c") << "\n";
    cout << expand("2(a3(b))") << "\n";
}
```

Three things to know:

- `pop()` and `pop_back()` return nothing. Read the top first, **as a copy**: `auto x = st.top(); st.pop();`. With
  `auto& x` the name refers to an element that no longer exists.
- `top()`, `back()` and `pop()` on an empty stack are undefined behaviour. No exception tells you about a closer without an
  opener, so test `empty()` whenever the input may be wrong.
- `'3'` is the number 51. `ch - '0'` gives 3. There is no `times * text` for strings either, hence the loop.
