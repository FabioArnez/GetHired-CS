Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern stk1
A page of markup is made of opening tags such as `<div>` and closing tags such as `</div>`, and a tag can sit
inside another tag of the same name. For every closing tag, find the opening tag that it closes.

- [ ] Two pointers, one from each end of the page, moving inwards and pairing the tags they meet :: That pairs the first tag with the last, which is right for `<a><b></b></a>` and wrong for `<a></a><b></b>`, where neighbours belong together.
- [ ] A dict from tag name to the position where that name was last opened :: A `div` inside a `div` overwrites the entry of the outer one, so the outer closing tag finds the wrong partner.
- [x] A stack of the opening tags that are not closed yet :: A closing tag belongs to the most recent opening tag that is still open, and that is the top of the stack. Nesting is the signal.
- [ ] A queue of the opening tags, taken from the front :: The front of a queue is the oldest open tag, the outermost one. A closing tag closes the innermost.
:::

::: pattern stk1
A drawing program records every stroke. Each time the user asks to take one back, the newest stroke that is
still on the canvas disappears. After a long session of strokes and take-backs, report the strokes that are
left, oldest first.

- [ ] A queue: add each stroke at the back, and remove from the front at a take-back :: A queue gives up its oldest item. A take-back must remove the newest stroke.
- [x] A stack: push each stroke, and pop at a take-back :: "The newest one that is still there" is the top of a stack. What is left on the stack at the end, read from the bottom, is the answer.
- [ ] A heap of the strokes :: A heap hands out the smallest item. Strokes have no size that matters here, only an order of arrival.
- [ ] A set of the strokes made so far, removing one at a take-back :: A set can say whether a stroke is there. It does not keep the order, so it cannot say which stroke is the newest.
:::

::: pattern stk2
People of different heights queue at a ticket desk, all facing the desk. The view of each person is blocked
by the nearest taller person in front of them. For everyone in the queue, name the person who blocks their
view, if there is one.

- [ ] One variable that holds the tallest person seen so far, walking from the desk backwards :: The tallest person in front is not always the nearest taller one. A person who is a little taller and stands closer blocks the view first.
- [ ] Sort the people by height :: Sorting loses who stands in front of whom, and "the nearest in front" is a question about position.
- [x] A stack of the people who can still block somebody, with heights falling from bottom to top :: "The nearest one before me that is larger" is the signal. Anyone who is no taller than the newcomer can never block a later person, so they leave the stack.
- [ ] A deque kept in order that drops people who are more than k places ahead :: Nothing here limits how far ahead the blocker may stand. There is no window, so nobody ever leaves for being too far away.
:::

::: pattern stk2
Exam papers lie in the order in which they were handed in, each with its score. For every paper, report the
score of the first paper handed in after it that scored lower.

- [ ] Walk from the last paper to the first and keep the lowest score seen so far in one variable :: That gives the lowest later score, not the first lower one. After 70, 60, 50 the first score lower than 70 is 60, and the lowest is 50.
- [ ] Two nested loops: for each paper, scan the later papers until a lower score turns up :: It is correct, and it costs n² steps when the scores keep rising, because then no scan ever stops early.
- [ ] A heap of all the scores :: A heap gives the lowest score of all, and it does not know which paper came after which.
- [x] A stack of the papers that still wait for a lower score :: "The first later item that is smaller" is the signal. The papers wait, and each new score answers every waiting score above it.
:::

::: pattern stk3
A kitchen log has two kinds of lines: "order N" when a customer orders dish number N, and "ready" when the
kitchen finishes a dish. The kitchen always finishes the orders in the order in which they came in. For every
"ready" line, report which dish it was.

- [ ] A stack: push each order, and pop at "ready" :: A stack would hand out the newest order. The kitchen finishes the oldest one that is still waiting.
- [x] A queue (a deque): append each order at the back, and take from the front at "ready" :: "In the order in which they came in" is first come, first served. The oldest order that is still waiting is at the front.
- [ ] A heap of the dish numbers :: A heap hands out the smallest number. The kitchen goes by time of arrival, and dish 3 may well be ordered before dish 1.
- [ ] A dict from dish number to the line on which it was ordered :: A dict finds an order when you know its number. A "ready" line carries no number: it needs the order that has waited longest.
:::

::: pattern stk3
A shop compares the price of each day with the lowest price of the 30 days before it, and reports the
difference. The list of daily prices covers many years.

- [ ] One variable that holds the lowest price so far :: "So far" never forgets. A low price from a year ago would still be used, although only the last 30 days count.
- [ ] A running total of the last 30 prices: add the price that enters, take off the price that leaves :: That updates a sum. A minimum cannot be corrected in that way: when the lowest price leaves, the total does not say which price is the lowest now.
- [x] A deque of candidate days, kept so that their prices rise from front to back :: "The lowest of the last k, at every step" is the signal. Beaten prices leave at the back, the front leaves when it is more than 30 days old, and the front is always the answer.
- [ ] A stack of the days that still wait for a lower price :: That finds, for each day, the next day with a lower price. This question looks back over a fixed number of days, and a stack cannot drop what has become too old.
:::
