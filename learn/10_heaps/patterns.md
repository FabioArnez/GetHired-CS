Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern heap2
A telescope records two billion brightness readings in one night, far more than fit into the memory of its
computer. In the morning the astronomers want the 100 brightest readings of the night.

- [ ] Store all the readings in a list, sort it in descending order and take the first 100 :: Two billion readings do not fit into memory, and nearly all of the sorting work would go into readings that are thrown away.
- [x] Keep a heap of the 100 brightest readings so far, with the faintest of them on top :: A few best items out of a huge stream. Each new reading is compared with the top only: it replaces the top or it is forgotten, and the memory holds 100 readings all night.
- [ ] One pass that keeps the brightest reading so far in a variable :: That finds the single brightest reading. The second brightest would need another pass, and the readings are gone once the night is over.
- [ ] Keep the last 100 readings in a queue (deque) :: A queue of fixed length keeps the newest 100 readings. The brightest ones may have come hours earlier.
:::

::: pattern heap2
A swimming club times every length that its members swim, all year round. A board at the pool shows the ten
fastest times so far, and it has to be right after every length.

- [ ] After every length, sort all the times of the year and take the first ten :: Correct, and every length would put the whole year in order again to change, at most, one line of the board.
- [x] Keep the ten fastest times in a heap, with the slowest of them on top :: The best ten so far, wanted after every arrival. A new time has to beat the slowest of the ten, and that is the one that leaves the board. The times are stored negated, so that `heapq` puts the slowest on top.
- [ ] A deque kept in order, as for the best value of a moving window :: That deque drops values when they have become too old. Here no time ever leaves because of its age: it stays on the board until ten better ones exist.
- [ ] Keep the fastest time so far in one variable :: That is the first line of the board. When a new time is the fourth fastest of the year, one variable cannot tell.
:::

::: pattern heap2
A chess site runs 40 tournaments at the same time. For each tournament it has a list of the games that are
still to be played, in the order of their starting times. The front page shows the next five games to start,
whatever the tournament.

- [ ] Put the games of all tournaments into one list, sort it by starting time and take the first five :: It works, and it reads and sorts thousands of games to show five. It also ignores that every list is in order already.
- [x] Put the first game of each tournament on a heap; pop the earliest and push the next game of the same tournament :: Several lists that are each in order, and the next few items overall are wanted. The next one is always at the front of one of the lists, so 40 entries are enough to find it.
- [ ] Read every game of every tournament and keep a heap of the five earliest so far :: That finds the right five, but it looks at every game. The lists are sorted, so the answer lies among their first few entries.
- [ ] Binary search in each list for the current time :: That finds where "now" falls in one sorted list. These lists hold only games that are still to come, so each front is known already. The open question is which front comes first, five times over.
:::

::: pattern heap2
Three lighthouses flash at regular intervals: one every 7 seconds, one every 11 and one every 13. A simulation
has to produce the flashes one after another in order of time, for as long as it runs.

- [ ] Work out all the flash times, sort them, then go through the sorted list :: The flashes never end, so there is no "all". Any point to stop at would have to be guessed in advance.
- [ ] Keep a heap of the k earliest flashes seen so far :: That technique picks a few best items out of many that arrive in no particular order. Here every flash is wanted, and each lighthouse delivers its own flashes in order already.
- [x] Keep the next flash of each lighthouse on a heap; pop the earliest and push the following flash of that lighthouse :: Three sources that each produce their items in order and never run out. The next item overall is always the next item of one of them, so three entries are enough.
- [ ] Put the flashes into a queue (deque) and serve them first come, first served :: A queue hands items out in the order in which they were put in. Somebody would first have to put the flashes in by time, and that is the task itself.
:::

::: pattern heap3
A website measures how long it takes to answer each request, and several million requests come in during a day. A screen
shows, up to date after every request, the time that separates the slowest 5 % of today's requests from all the others.

- [ ] Keep the k slowest requests so far in a heap, with the fastest of them on top, and forget the rest :: That is right for a fixed number k. Five percent of a growing number grows, and the new place then belongs to a request that has been forgotten.
- [ ] Put each time into a list, and sort the list whenever the screen is updated :: It gives the right number, and it puts millions of times in order again to read a single one of them, after every request.
- [x] Two heaps that split the requests at the 5 % mark: the slowest with their smallest on top, the others with their largest on top :: Values keep arriving, and the question is about a place in the sorted order that moves as the day goes on. Only the two values next to that place matter, and at most one of them changes sides per request.
- [ ] Keep a running total and a count, and show the average :: The average says little about the slowest requests: a few very slow ones pull it up, and it does not tell where the slowest 5 % begin.
:::

::: pattern heap3
A laboratory has one machine for blood samples. Every sample has to rest before it may go into the machine, and each has its
own time from which it is allowed. Every sample also has a degree of urgency. New samples come in all day. Whenever the machine is
free, the most urgent of the samples that have rested long enough is next.

- [ ] One heap of all the samples, the most urgent on top :: The sample on top may still have to rest. Then the machine cannot take it, and the samples that could go in are hidden below it.
- [ ] One heap of all the samples, the one that has finished resting first on top :: That hands over the sample that has been allowed for the longest time. The next one has to be the most urgent.
- [x] One heap ordered by the time from which a sample is allowed, and a second one ordered by urgency: when its time has come, a sample moves from the first to the second :: Two questions with two different orders: "who is allowed next?" and "who of the allowed ones is the most urgent?" Each heap answers one of them, and every sample crosses once.
- [ ] A queue (deque) that serves the samples in the order in which they came in :: A queue knows neither how long a sample has to rest nor how urgent it is. Both decide here.
:::
