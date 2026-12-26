Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern bs1
A phone app holds 2 000 000 names in alphabetical order. While the user types, it must show after every key
press how many names start with the letters typed so far.

- [ ] Scan the whole list after every key press and count the names that start with those letters :: Correct, and 2 000 000 looks for every key press. The list is in alphabetical order, and a scan makes no use of that.
- [x] Binary search twice: for the first such name, and for the first name after them :: In alphabetical order all names with the same beginning stand together. The count is the distance between two boundaries, and each takes about 21 looks.
- [ ] Put all names in a set and look the typed letters up :: A set answers "is exactly this name there?". The typed letters are only the beginning of a name, and a set cannot be asked about beginnings.
- [ ] Count the names in a dict from name to count :: The keys would be whole names. Finding every key with a given beginning means looking at all the keys.
:::

::: pattern bs1
A string of 100 000 lamps is wired in a row. One connection has come loose, so every lamp before it lights up
and every lamp after it stays dark. Walking to a lamp to look at it takes a minute. Find the loose connection.

- [ ] Walk along the string from the first lamp and stop at the first lamp that is dark :: Correct, and up to 100 000 minutes of walking, which is about ten weeks.
- [ ] Sort the lamps by brightness :: They already hang in the only order that matters, and sorting would need a look at every lamp first.
- [x] Look at the middle lamp, keep the half where lit turns to dark, and repeat :: "Lit, ..., lit, dark, ..., dark" is a yes-or-no test that switches once along the row. Every look halves what is left: 17 looks.
- [ ] One pass with a set of the lamps seen so far :: A set remembers what has been looked at. Nothing here has to be remembered: the task is to decide where to look next.
:::

::: pattern bs2
A travel site knows the price of a flight for each of the next 300 days. The price falls from day to day until
one cheapest day, and rises from day to day after it. Asking for the price of one day is a slow request. Find
the cheapest day.

- [ ] Ask for the price of each of the 300 days, one after the other, and keep the smallest :: Correct, with 300 slow requests. The shape of the prices allows about 18.
- [ ] Ask for all the prices, sort them and take the first :: Sorting needs all 300 prices first, and fetching them is the cost to avoid.
- [x] Halve the range of days: compare the middle day with the day after it :: "Falls, then rises" means two neighbouring prices prove on which side the cheapest day lies: keep the half in which the price is still going down. Each pair of requests halves the range.
- [ ] A window that grows on the right and shrinks on the left :: A window looks for the best stretch of days and reads every day on its way. Here a single day is wanted and every read is expensive.
:::

::: pattern bs2
An archive holds 2 000 000 invoices in the order of their numbers. The numbers start at 1 and go up by one each
time, but one invoice was never filed, so one number is missing. Reading the number of an invoice means fetching
it from storage. Find the missing number.

- [x] Fetch the middle invoice and compare its number with its place in the row :: Before the gap the invoice in place i carries the number i, and after the gap every number is one too high. One fetch tells on which side the gap is, so half of the row can go each time: about 21 fetches.
- [ ] Fetch every invoice and compare its number with the one before it :: Correct, with two million fetches. The order of the numbers allows far fewer.
- [ ] Add up all the numbers and subtract the sum from the sum of 1 to 2 000 001 :: That does give the missing number, after fetching every invoice.
- [ ] Put all the numbers in a set, then test 1, 2, 3 and so on :: It fetches every invoice and stores two million numbers, to answer a question that the order of the numbers answers almost for free.
:::

::: pattern bs3
A workshop has 5 000 leftover ribbons of different lengths, measured in millimetres, some of them many metres
long. It needs 20 000 pieces that all have the same length, and a ribbon may be cut into several pieces. What
is the longest piece length for which the ribbons give enough pieces?

- [ ] Sort the ribbons by length and read off one of them :: The answer is usually not the length of any ribbon: a long ribbon gives several pieces. Sorting compares the ribbons with each other, and the question is about a cut length.
- [ ] A window that grows on the right and shrinks on the left over the list of ribbons :: A window finds the best stretch of neighbouring ribbons. Neighbours mean nothing here, because every ribbon is cut on its own.
- [x] Binary search on the piece length; one pass checks one length :: The answer is a number to choose, one length is easy to check by counting the pieces that every ribbon gives, and a shorter piece never gives fewer pieces. So the answers switch once, and the lengths can be halved.
- [ ] Two pointers closing in from both ends of the sorted lengths :: That technique looks for two values that belong together, such as a pair with a given sum. Nothing here pairs one ribbon with another.
:::

::: pattern bs3
An audiobook has 900 chapters of very different lengths. You want to hear it in at most 30 days, in order, a
run of whole chapters each day. What is the smallest daily listening time that makes this possible?

- [ ] A window over the chapters that grows on the right and shrinks on the left :: A window finds one best run of chapters. Here every chapter must go into some run, and all the runs depend on one shared limit.
- [x] Binary search on the daily time; one pass checks one limit :: "The smallest limit that is enough": one limit is easy to check by filling each day as far as it goes, and a larger limit never needs more days.
- [ ] Running totals, then one subtraction per question :: Running totals give the length of any run of chapters in one step. They do not say where the runs should end.
- [ ] Sort the chapters by length, longest first :: The chapters have to be heard in order. Sorting them answers a question that nobody asked.
:::
