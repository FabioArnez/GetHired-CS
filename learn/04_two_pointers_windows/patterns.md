Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern two1
A lift carries at most two people and at most 150 kg. The weights of the people waiting are listed from the
lightest to the heaviest. What is the smallest number of trips that takes everybody up?

- [ ] One pass with a set of the weights, asking for the partner `150 - weight` :: A set finds a partner of exactly that weight. Any partner who is light enough will do here, and "light enough" is not one value you can look up.
- [x] One position at each end of the list, moving towards each other :: The list is sorted and the question is about pairs. The heaviest person shares with the lightest if the two fit. If not even the lightest fits, nobody does, and the heaviest rides alone.
- [ ] Put the weights in a heap and send the two lightest up together each time :: Pairing the two lightest uses up the only people who could have shared with a heavy one: 50, 60, 90 and 100 kg then need three trips where two are enough.
- [ ] Slide a window of two neighbours along the list :: Neighbours in a sorted list have similar weights. The pairs that save trips are a heavy person with a light one, from opposite ends of the list.
:::

::: pattern two1
The houses of a long street are listed from west to east by their position in metres, measured from the post
office: negative numbers lie to the west of it, positive numbers to the east. Produce the list of the houses'
distances from the post office, the largest first.

- [ ] Turn every position into a distance, then sort the list of distances :: That works, at n log n steps. It ignores what the order already tells you: the farthest house that is left is always the first or the last of the list.
- [ ] One pass from west to east that appends the distance of each house in turn :: Along the street the distances first fall and then rise again, so a single pass from one end does not give them in order.
- [x] One position at each end: take the farther house, move that end inwards :: The list is sorted, so the largest distance that is left always sits at one of its two ends. Comparing the ends and closing in gives the distances from largest to smallest in one pass.
- [ ] A set of the distances seen so far :: A set answers "was this value seen before?". Nothing here asks that, and a set keeps no order.
:::

::: pattern two2
A hire shop has a list of its bike frame sizes and a list of the smallest frame size that each waiting child
can ride, both sorted from small to large. A child can take any bike of that size or larger, and each bike
goes to one child. How many children can get a bike?

- [ ] A set of the bike sizes, asked for each child's size :: A set finds a bike of exactly that size. A larger bike will do as well, and a bike that has been given out must not be found again.
- [ ] For each child, search the bikes from the start for the first free one that fits :: That reads the same small bikes again for every child: n × m steps. A bike that is too small for one child is too small for all the later ones too.
- [x] One position in each list, both walking from small to large :: Both lists are sorted and the question compares a value of one with a value of the other. If the bike fits the child, both positions move on. If it is too small, it is too small for every later child, so only the bike position moves.
- [ ] One position at each end of the bike list, closing in :: Closing in from both ends pairs small with large. Here the smallest child should get the smallest bike that fits, so both positions walk the same way, one in each list.
:::

::: pattern two2
A lab has a box of 2 000 weights and needs three of them that together come as close as possible to 500
grams. The total may be a little over or a little under.

- [ ] Three nested loops that try every group of three weights and keep the closest total :: 2 000 weights make about 1 300 000 000 groups of three. That is too many, when two of the three loops can be replaced by one walk.
- [x] Sort, fix one weight at a time, and close in on the other two from both ends :: Three values at once: one gets an ordinary loop, and the other two are then a question about a pair in sorted data. That is 2 000 short walks, about n² steps.
- [ ] One pass with a set, asking for the weight that completes 500 :: A set must be asked for one exact value. "As close as possible" names no exact value, and two more weights are missing, not one.
- [ ] Sort the weights and slide a window of three neighbours along them :: The best three need not be neighbours in sorted order. With the weights 100, 150, 240, 250 and 260 the best group is 100 + 150 + 250, exactly 500, and the 240 lies between them.
:::

::: pattern win1
A weather station stores one temperature for every hour of a year. A heat warning is due whenever the average
of 24 hours in a row is above 30 degrees. Count the 24-hour stretches that call for a warning.

- [ ] For every starting hour, add up the 24 readings that begin there, from scratch :: That adds 24 values for each start, and two neighbouring stretches share 23 of them. The repeated work is the thing to remove.
- [x] Slide a window of 24 hours: add the entering hour, subtract the leaving one :: Every stretch has the same length, and each is the one before it shifted by an hour. So the sum is corrected in two steps, and the average is above 30 exactly when the sum is above 24 × 30.
- [ ] Keep a running total and a dict of the totals seen so far :: That finds a stretch with a given sum when its length is unknown. Here it is the other way round: the length is given, and the sum is what you want to know.
- [ ] Grow a window on the right and shrink it on the left while it is too hot :: There is nothing to grow or shrink. Every stretch that is asked about is exactly 24 hours long.
:::

::: pattern win1
A puzzle gives you a long text and a word of 6 letters. Find every place in the text where 6 letters in a row
are the letters of the word in some order.

- [ ] Sort every stretch of 6 letters and compare it with the sorted word :: That is correct, and it sorts 6 letters again at every position although the stretch has changed by one letter only. The repeated work grows with the length of the word.
- [ ] Grow a window on the right and shrink it on the left while a condition is broken :: The length is fixed by the word: a stretch of 5 or of 7 letters can never be an answer, so there is nothing to grow or shrink.
- [ ] A table of running totals over the text :: A running total is one number, and subtracting two of them gives a sum. Whether two groups of letters match depends on a count for every letter, not on one number.
- [x] Slide a window of 6 letters, keeping a count of each letter in it :: Every stretch has the length of the word, so the window has a fixed size. Its state is a count per letter: one count goes up for the letter that enters, one goes down for the letter that leaves, and the counts are compared with those of the word.
:::

::: pattern win2
Parcels wait in a queue, each with its weight. A van can carry at most 800 kg and must take a run of parcels
that stand next to each other in the queue. What is the largest number of parcels it can take in one trip?

- [ ] Sort the parcels by weight and load the lightest ones first, until the van is full :: That gives the most parcels if any parcels could be chosen. The load must be an unbroken run of the queue, and sorting destroys the queue.
- [ ] Slide a window of fixed size along the queue :: There is no size to fix. The number of parcels is what the question asks for.
- [x] Grow a run parcel by parcel; drop parcels from its front while it is too heavy :: "The longest run such that ...", with weights that are all positive: a longer run is only ever heavier. So one end takes parcels in, the other lets them go while the load is over the limit, and neither end moves back.
- [ ] Keep a running total and a set of the totals seen so far :: That answers "is there a run that weighs exactly 800 kg?". A lighter run is fine here, so there is no single earlier total to ask for.
:::

::: pattern win2
A runner's diary lists the kilometres she ran on each day. What is the smallest number of days in a row in
which she covered at least 100 km?

- [x] Grow a window day by day; shrink it on the left while it still holds 100 km :: The shortest run that is "enough", with distances that are never negative. Once a window is enough, the only question is how much of its left side it can lose, and each window that is still enough is a candidate.
- [ ] A window of fixed size, tried for every size from 1 day upwards :: Each size needs its own pass over the diary, and there can be n sizes: about n² steps. Let one window find its own size.
- [ ] Sort the days by distance and add up the longest runs first :: That finds the fewest days if any days could be picked. They must be days in a row, and sorting breaks up the calendar.
- [ ] Keep a running total and a dict of the totals seen so far, asking it for `total - 100` :: That finds days in a row that add up to exactly 100 km. "At least 100" names no single earlier total to look up.
:::
