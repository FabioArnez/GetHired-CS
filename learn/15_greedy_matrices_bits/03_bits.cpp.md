## In C++

The operators `&`, `|`, `^`, `~`, `<<` and `>>` are written as in Python. The difference is that every type has a
fixed number of switches: 32 for `unsigned`, 64 for `uint64_t`.

```cpp run like=predict3
#include <bitset>

int main() {
    unsigned a = 0b1100, b = 0b1010;
    cout << bitset<4>(a ^ b) << " ";  // the lowest 4 switches as text
    cout << (a ^ a) << " " << (a ^ 0) << " " << show(((a ^ b) ^ b) == a) << "\n";
}
```

The header `<bit>` has the counts ready-made. They take unsigned types only:

```cpp
unsigned x = 0b01011010;
int on = popcount(x);           // 4: the number of switches that are on
int lowest = countr_zero(x);    // 1: the position of the lowest one that is on
bool one = has_single_bit(x);   // false: true only for a power of two
```

Four things to know:

- `1` is an `int`. For a switch at 31 or above, write `1ULL << k`. The type of the variable on the left does not help:
  `uint64_t mask = 1 << 40;` goes wrong before the result is stored.
- A shift by the number of switches or more is undefined, not 0. For a `uint64_t`, `k` must stay between 0 and 63.
- `x & mask == 0` means `x & (mask == 0)`: here `==` binds tighter, the other way round from Python. `cout << a ^ b`
  has the same problem. Put the brackets.
- Use unsigned types for bit work. `>>` on a negative `int` brings in copies of the sign, and a loop until the number
  is 0 would never end.
