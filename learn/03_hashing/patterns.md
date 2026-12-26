Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern hash1
A turnstile logs the card number of everyone who enters, in order of arrival. Report the first card number that
enters for a second time.

- [x] One pass with a set of the numbers seen so far :: Each arrival asks "seen before?". Walking in arrival order makes the first yes the answer.
- [ ] Sort the log, then compare neighbours :: Sorting does bring equal numbers together, but it destroys the order of arrival, so you can no longer tell which number repeated first.
- [ ] Count every number in a dict, then take the largest count :: A count says how often, not which repeat came first, and it needs the whole log before it can answer.
- [ ] Keep the numbers in a heap :: A heap hands you the smallest item. Nothing here asks for the smallest or the largest.
:::

::: pattern hash1
A weather station stores one temperature per hour. For every reading, report how many hours ago the same
temperature was last measured, or 0 if it never was.

- [ ] A set of the temperatures seen so far :: A set can only say yes or no. The question is "how long ago?", so the memory must also hold a position.
- [x] A dict from temperature to the hour it was last seen :: The key is what you ask about, the value is what you need when the answer is yes: the hour to subtract.
- [ ] For each reading, a loop backwards over the earlier readings :: It works and costs up to n steps per reading: n² in total for a long record.
- [ ] Sort the readings by temperature :: Sorting loses the hours, and the answer is a difference between hours.
:::

::: pattern hash2
A text has 300 000 words. Report the word that occurs most often.

- [ ] A set of the words :: A set keeps each word once and forgets how many times it came.
- [x] Count the words in a dict (or a `Counter`), then take the largest count :: One pass to count, one pass over the counts to find the largest.
- [ ] For each word, call `words.count(word)` and keep the best :: `count` scans the whole list. Doing that once per word is n² steps.
- [ ] A running total :: Running totals answer questions about sums of consecutive stretches. Here the order of the words does not matter at all.
:::

::: pattern hash2
A list holds many words. Print the words that are the same length together, one line per length.

- [ ] Count the lengths in a dict :: A count would tell you how many words have each length, but the words themselves are needed.
- [ ] Two nested loops that compare every word with every other :: That finds the groups in n² steps. One pass is enough if each word can be sent straight to its group.
- [x] A dict from length to the list of words with that length :: Grouping: compute a key for each item and append the item to the list stored under that key.
- [ ] A set of the lengths seen so far :: That records which lengths occur and loses the words.
:::

::: pattern hash3
A file holds the rainfall of each day of the last ten years. An app must answer thousands of questions of the
form "how much rain fell from day a to day b?".

- [ ] Add up the slice for each question :: Each answer then costs as many steps as the stretch is long, thousands of times over.
- [x] Running totals: one list where entry k is the rain of the first k days :: After one pass to build it, every answer is a single subtraction.
- [ ] A dict from each day to its rainfall :: The list already gives a day's rainfall in one step. The slow part is adding up a stretch.
- [ ] Sort the days by rainfall :: The questions are about stretches of the calendar. Sorting scrambles the calendar.
:::

::: pattern hash3
An account statement lists deposits (positive) and withdrawals (negative) in order. Decide whether some run of
consecutive entries adds up to exactly zero.

- [ ] Two nested loops over every start and every end, adding up each run :: Correct and slow: n² runs, and adding each one up makes it worse.
- [ ] A set of the amounts seen so far :: That finds one deposit cancelled by one withdrawal, but a run can have any number of entries.
- [x] Keep a running total and a set of the totals seen so far :: If the same running total appears twice, the entries between the two moments add up to zero.
- [ ] Count how often each amount occurs :: Counts ignore order, and "consecutive" is all about order.
:::

::: pattern hash4
A railway yard holds 50 000 wagons, coupled into trains. A scanner has noted every coupling as a pair: the number
of a wagon and the number of the wagon right behind it. The pairs are in no particular order. Report how many
wagons the longest train has.

- [ ] From every wagon, follow the couplings to the last wagon and count :: It finds the answer, but a train of 1 000 wagons is walked from its first wagon, again from its second, and so on: about 500 000 steps for that one train.
- [ ] Sort the pairs by the number of the wagon in front, then compare neighbours :: The numbers are only names. A wagon with the next higher number may stand in another train.
- [x] Put the pairs in a dict and the rear wagon of each pair in a set, then walk only from the wagons that are not in the set :: Each item names the one behind it, and whole rows are asked for. A wagon that stands behind no other is the front of a train, and walking from the fronts only follows every coupling once.
- [ ] Count how often each wagon number occurs in the pairs :: A count of 1 marks the two ends of a train and a count of 2 the wagons in the middle. It does not say which ends belong together, or how far apart they are.
:::

::: pattern hash4
An archive holds 200 000 saved versions of many documents. Each version stores the number of the version that it
replaced, or nothing if it was the first one, and no version was replaced twice. For every document, print its
versions from the newest back to the first.

- [ ] For every version, walk back to the first one and print what you pass :: That prints a document with 30 versions 30 times, each time from a different version, and only one of those lists begins with the newest.
- [ ] Sort all the versions by number and print them from the highest down :: Documents are edited side by side, so their numbers are mixed. Sorting does not say which versions belong to one document.
- [ ] Group the versions in a dict under the number of the version that each one replaced :: No version was replaced twice, so every group would hold a single version. Two versions of one document share a document, not a predecessor.
- [x] Collect the numbers of all replaced versions in a set, then walk back only from the versions that are not in it :: Every version leads to one other version, and nothing leads to the newest version of a document. That is where each walk has to begin, and every version is then printed once.
:::
