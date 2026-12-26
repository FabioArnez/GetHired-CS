Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern intv1
Twenty volunteers listened for a nightingale through one night. Each of them wrote down every stretch during
which they heard it sing, with a start time and an end time. Their notes overlap, because several of them
often heard the same song, and the notes were collected in no particular order. Report how many separate
bouts of singing there were: stretches of song with silence before and after.

- [ ] Sort the notes by start, then compare each note with the note before it: a bout begins when it starts after that one has ended :: Close, and wrong for a short note that lies inside a long one. The short note ends early, and the next note, still inside the long one, would be taken for a new bout.
- [x] Sort the notes by start, then one pass that carries the furthest end so far: a note that starts after it begins a new bout :: Stretches with a start and an end, in no order, that have to be joined where they overlap. After sorting by start, one comparison with the furthest end so far says whether a note continues the bout or begins a new one.
- [ ] Keep the k longest notes in a heap :: The length of a note says nothing about which other notes it overlaps. And no best few are asked for: every note belongs to some bout.
- [ ] A window that grows on the right and shrinks on the left, over the notes as they were collected :: A window needs its items in a meaningful order and drops them on the left for good. These notes are in no order, and a long early note can still matter after many later ones have ended.
:::

::: pattern intv1
A gardener puts 60 sprinklers along a hedge that is 500 metres long. Each sprinkler waters the hedge from one
position to another, both given in centimetres from the left end of the hedge. The list is in the order in
which the sprinklers were bought. Is every part of the hedge watered?

- [ ] Add up the lengths that the sprinklers water: the hedge is covered if the sum reaches 500 metres :: Where two sprinklers overlap, that part is counted twice. The sum can be far above 500 metres while a part of the hedge stays dry.
- [ ] Binary search for the first position that is not watered :: Binary search needs a yes-or-no question whose answers are in order: first all no, then all yes. "Is this position watered?" can switch back and forth any number of times along the hedge.
- [ ] Two pointers that close in from the two ends of the hedge :: Closing in works when one look at the two ends rules one of them out. The first and the last sprinkler say nothing about a dry part in the middle.
- [x] Sort the sprinklers by where they start, then one pass that carries the furthest position watered so far :: Pairs of a start and an end in no useful order, and a question about what they cover together. After sorting, a dry part shows as a sprinkler that starts beyond the furthest position reached so far, or as a hedge that goes on after the last one.
:::

::: pattern intv2
A hospital ward keeps a record of last year: for each of 9 000 patients, the time of admission and the time
of discharge. The manager wants a chart of the number of occupied beds over the year: every moment at which
that number changed, and what it changed to.

- [ ] Sort the stays by admission, then one pass that carries the latest discharge so far :: That pass knows whether the ward is empty or not. It joins overlapping stays into one stretch and loses how many of them are running inside it.
- [ ] For every minute of the year, count the stays that contain it :: Correct and slow: half a million minutes times 9 000 stays, and in most of those minutes nothing changes.
- [x] Make an admission event (+1) and a discharge event (-1) for every stay, sort all the events by time, and walk them with a running count :: "How many at the same time" is the signal. The number changes only at an admission or a discharge, so 18 000 sorted events tell the whole story.
- [ ] A window that grows on the right and shrinks on the left, over the stays sorted by admission :: A window drops its items on the left, in the order in which they came in. Patients do not leave in the order of their arrival: someone admitted in January may still be there when dozens of later patients have gone home.
:::

::: pattern intv2
A television channel has a list of its 30 000 advert breaks of last year, each with a start and an end,
sorted by time. A viewer's set-top box logged the 12 000 periods in which the television was switched on,
also sorted by time. In neither list do two entries overlap. How many advert breaks did the viewer see at
least a part of?

- [ ] Test every advert break against every period in which the television was on :: Correct and slow: 360 million tests. It also ignores that both lists are sorted.
- [ ] Put both lists into one list, sort it by start and sweep it, carrying the furthest end so far :: The sweep joins everything that overlaps into one group and forgets which list an interval came from. A break that overlaps a viewing period is what you are looking for, and after the join you cannot see it any more.
- [x] Walk both lists with two pointers: compare the current break with the current period, then move on in the list whose current interval ends first :: Two lists that are each sorted and free of overlaps, and a question about both together. The interval that ends first cannot overlap anything later in the other list, so one walk of 42 000 steps is enough.
- [ ] For each advert break, binary search in the viewing periods for one that overlaps it :: It works: 30 000 searches of about 14 looks each. But it uses the order of only one of the two lists. Both are sorted, and one walk through both needs a tenth of that work and no searching.
:::
