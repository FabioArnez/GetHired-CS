## In Rust

The operators `&`, `|`, `^`, `<<` and `>>` are written as in Python, and `~x` is written `!x`. Every type has a fixed
number of switches: 32 for `u32`, 64 for `u64`.

```rust run like=predict3
fn main() {
    let (a, b) = (0b1100_u32, 0b1010_u32);
    println!("{:04b} {} {} {}", a ^ b, a ^ a, a ^ 0, (a ^ b) ^ b == a);
}
```

The counts are methods of the number:

```rust
let x = 0b0101_1010_u32;
let on = x.count_ones();           // 4: the number of switches that are on
let lowest = x.trailing_zeros();   // 1: the position of the lowest one that is on
let one = x.is_power_of_two();     // false: true only when exactly one switch is on
let row = format!("{x:08b}");      // "01011010"
```

Four things to know:

- `!x` turns all 32 or 64 switches around, so `!5_u8` is 250 and `!5_i32` is -6, as in Python.
- A shift by the number of switches or more panics in a debug build. Switches that are pushed out at the end are
  dropped without a panic: `0x80_u8 << 1` is 0.
- `x & mask == 0` means `(x & mask) == 0`, as in Python. In C++ and Java it does not, so write the brackets if others
  read your code.
- `x - 1` panics for an unsigned 0 in a debug build. Test for 0 first, or use `x.wrapping_sub(1)`.
