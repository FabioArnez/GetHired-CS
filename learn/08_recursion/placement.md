Questions for the placement check: can the learner already read a recursion, count its calls and see when it
never ends?

::: predict
`fold` calls itself once. What does this program print?

```python
def fold(word, i):
    if i == len(word):
        return "|"
    return word[i] + fold(word, i + 1) + word[i]

print(fold("abc", 0))
```

Each call puts its letter in front of what the inner call returns and once more behind it. The innermost call,
with `i = 3`, returns `"|"`. On the way back the call with `i = 2` makes `c|c`, the call with `i = 1` makes
`bc|cb` and the first call makes `abc|cba`: the part after the `|` is built by the calls as they return, the
deepest first.
:::

::: quiz
How many calls of `f` are made in all, the first one included, when this program runs `f(4)`?

```python
def f(n):
    if n == 1:
        return 1
    return f(n - 1) + f(n - 1)

print(f(4))
```

- [ ] 4: one for each value of `n` from 4 down to 1 :: That would be the count if each call made one call. Each call here makes two, and each of those makes two again.
- [ ] 7: one first call and two for each of the three steps down :: Two calls per level is not what happens: the two calls on one level each make two calls on the next. Write down the number of calls on each of the four levels.
- [ ] 8: the number of base cases :: Eight calls reach `n == 1`, yes. The calls above them, which made them, count as well.
- [x] 15: levels of 1, 2, 4 and 8 calls :: Right. The calls double from one level to the next, and there is one level for each value of `n` from 4 down to 1.
:::

::: quiz
What happens when this program runs?

```python
def steps(n):
    if n == 0:
        return 0
    return 1 + steps(n - 2)

print(steps(5))
```

- [ ] It prints 2 :: Follow the argument: 5, 3, 1, and then? The test is `n == 0`, and the next value is not 0.
- [ ] It prints 3 :: That counts the calls with n = 5, 3 and 1. The call with n = 1 is not a base case, so it calls again. With which argument?
- [x] It stops with a `RecursionError` :: Right. From 5 the argument goes 3, 1, -1, -3 and so on: it passes over 0, the base case is never reached, and Python stops the program when about 1000 calls are open.
- [ ] It runs for ever, until the program is stopped by hand :: Every call that waits takes up a frame, and Python limits how many may be open at once. What does it do when that limit, about 1000, is reached?
:::
