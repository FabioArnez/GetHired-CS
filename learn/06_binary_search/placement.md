Questions for the placement check: can the learner already write a boundary search, halve data that is not
plainly sorted, and binary-search a range of answers?

::: predict
`nums` is sorted. What does this print?

```python
def boundary(nums, limit):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > limit:
            hi = mid
        else:
            lo = mid + 1
    return lo

nums = [3, 5, 5, 8, 13]
print(boundary(nums, 5), boundary(nums, 2), boundary(nums, 20))
```

The loop returns the first position whose value is greater than `limit`. The first value greater than 5 is the
8 at position 3, so equal values are stepped over. Every value is greater than 2, so the answer is 0. No value
is greater than 20, so the answer is `len(nums)`, which is 5: one past the end, not a valid index.
:::

::: quiz
A list of 1 000 000 numbers rises strictly up to one highest value and falls strictly after it. A loop looks at
position `mid` and finds `nums[mid] > nums[mid + 1]`. What may it throw away?

- [ ] Nothing: the list is not sorted, so halving is not allowed :: Halving needs a look that proves where the answer cannot be, and this list has one. Think about what a fall at `mid` says about the highest value.
- [x] Every position to the right of `mid` :: The list is falling at `mid`, and it falls only from the highest value onwards. So the highest value is at `mid` or to its left.
- [ ] Every position to the left of `mid`, and `mid` itself :: That would be right after a rise. A fall means the top has been reached or passed, so the top is not to the right.
- [ ] Only position `mid + 1` :: It is ruled out, but so is everything after it: once the list falls, it keeps falling.
:::

::: quiz
A print shop must choose the speed setting of its press, a whole number from 1 to 1 000 000 000, and wants the
lowest setting with which all orders are ready by the deadline. For one given setting, a single pass over the
50 000 orders tells whether it is enough, and a higher setting is never worse. About how many order visits does
a good solution need?

- [ ] About 50 000: one pass is enough :: One pass checks one setting. Which setting would you check? Finding the lowest one that passes takes several checks.
- [x] About 1 500 000: some 30 passes :: A billion settings can be halved about 30 times, and each halving costs one pass: binary search on the answer.
- [ ] About 50 000 000 000 000: one pass for each setting :: That tries the settings one by one. "A higher setting is never worse" means the answers switch once, so the range can be halved.
- [ ] About 2 500 000 000: every order with every other order :: Pairs of orders are not what is being chosen. The thing to choose is one number, the setting.
:::
