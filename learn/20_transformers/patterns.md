Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern att1
A new flat should get a price made from the prices of 500 flats that were sold before. Flats that resemble it should count
more, and the program should learn from its errors which features make two flats alike.

- [ ] Store the sold flats in a dict and look up the new one by its features :: No two flats have exactly the same features, so nearly every question would find nothing.
- [ ] Find the one sold flat that resembles the new one most, and take over its price :: The choice jumps from one flat to another. A small change of what "alike" means changes nothing in between, so there is no gradient to learn from.
- [x] Score every sold flat against the new one, and mix the prices by shares :: Amounts that depend on the content and have to be learned: a soft lookup. All shares react smoothly to the scores.
- [ ] Train one weight for each sold flat and take the weighted sum of the prices :: Those weights would be the same for every new flat. Here they have to depend on the flat that asks.
:::

::: pattern att1
A model compares a question with stored items by multiplying two vectors position by position and adding up. With vectors of
16 numbers it learns well. With 2 048 numbers every question takes practically everything from a single item, from the very
first step, and hardly anything is learned.

- [x] Divide the scores by the square root of the length of the vectors :: A sum of 2 048 random terms spreads far more than one of 16. The division brings the scores back to the same size for every length.
- [ ] Subtract the largest score from all scores before they become shares :: That protects against numbers that are too large to store. The differences stay the same, and so do the shares.
- [ ] Limit the length of the gradient before every step :: That helps when gradients are too large. Here they are nearly 0, because the shares hardly react to the scores.
- [ ] Divide the shares by the number of stored items :: One item would still have practically everything, and the shares would no longer add up to 1.
:::

::: pattern att2
A model reads a text and has to guess, at every place at once, which word comes next. In training its guesses are almost
perfect from early on. When it has to write a text of its own, it produces nonsense.

- [ ] Leave the filler words out of the average error :: Filler makes the average look better than it is. It does not explain guesses that are almost perfect at real words.
- [ ] Compute the shares over all words, then set those of later words to 0 :: The remaining shares no longer add up to 1, and what is missing still tells something about the later words.
- [ ] Collect more texts, because the model has learned these by heart :: Learning by heart takes time and shows on new texts. These guesses were perfect early. What could the model have read?
- [x] Close all later words before the shares are computed :: The word to be guessed is the next word of the input, and the model was allowed to look at it. With scores of minus infinity, later words have no influence at all.
:::

::: pattern att2
Every word collects information from the other words by one lookup. Some words need two things at a time, for example a verb
and a name, and what they receive is a blur of both. The model must not get more parameters.

- [ ] Multiply the scores by a large number, so that the lookup becomes sharp :: Then it picks one of the two words and loses the other. Two things are needed.
- [x] Cut the vectors into parts, with a lookup of its own for each part :: Each part has its own shares and can look somewhere else. The widths add up to the old width, so the number of parameters stays the same.
- [ ] Add a second lookup of the same width and add the two results :: Two lookups are the right idea. At full width they need twice as many parameters.
- [ ] Do the same lookup twice and take the average :: The same scores give the same shares, and the average of two equal blurs is the same blur.
:::

::: pattern att3
A model of 4 equal layers trains well. With 40 of these layers even the error on the training data is higher, and the first
layers hardly move from their starting values.

- [ ] Collect more training data :: More data helps a model that fits the training data too closely. This one does not fit them well enough.
- [ ] Make every layer twice as wide :: Each layer could do more, but the signal still has to pass through all 40 of them on its way back.
- [x] Let every layer add its result to its input :: The output is then the input plus small contributions, and the gradient has a direct way back to the first layers.
- [ ] Limit the length of the gradient before every step :: A limit only makes gradients shorter. Those of the first layers are too short already.
:::

::: pattern att3
A new model chooses the next word from a list of 20 000. Before the first training step it reports an error of 38, measured
as the negative log of the chance it gave to the right word. You want to know at once whether that can be right.

- [ ] Train for an hour and see whether the error falls :: It will probably fall, with or without a mistake in the code. That costs an hour and does not answer the question.
- [ ] Count the parameters and compare them with the plan :: A useful check for missing or doubled layers. It says nothing about the scores that the layers produce.
- [ ] Compare it with the error that a finished model of the same size and kind reaches :: That says how far there is to go, not whether the starting point is right.
- [x] Compare it with the error of a model that gives every word the same chance :: That is the log of 20 000, about 9.9. An error of 38 means that the untrained model is very sure of wrong words, so its scores start out far too large.
:::

::: pattern att4
A model reads a robot's list of moves and says where the robot ends up. Every move collects from all other moves, with
shares that depend only on what the moves are, and at the end the average is taken. For "left, drive, right, drive, drive"
and "right, drive, drive, left, drive" it always names the same place.

- [x] Add to every move something that says at which place it stands :: The model receives the same set of moves in both cases. Only an input that differs from place to place lets it tell the two apart.
- [ ] Train with many more pairs of lists that contain the same moves in another order :: The model computes the same result for both, whatever its parameters are. No example can teach it a difference that it cannot see.
- [ ] Use several lookups side by side :: Each of them can look for something else, and each of them still adds up the same terms in another order.
- [ ] Use longer vectors for the moves :: They describe each move in more detail. The place of the move is still not in them.
:::

::: pattern att4
A model reads log files and should notice an error that comes three lines after a warning. It learned this from short files. In
long files it misses the same pair of lines far down, at line numbers that never occurred in training.

- [ ] Add to every line a trained vector that belongs to its line number, up to the longest file :: The model has to learn the pair again for each place, and line numbers that never occurred have no trained vector at all.
- [ ] Leave the line numbers out :: Then "three lines after", "three lines before" and "three hundred lines after" are all the same to the model.
- [x] Let the score of two lines depend on the difference between their line numbers :: "Three lines after" is a distance, and it means the same everywhere. Turning queries and keys by an angle that grows with the line number has this effect.
- [ ] Fill up all files to the same length :: Then they fit into one batch. The pair still stands at places that the model does not know.
:::

::: pattern att5
A program writes a report word by word. For each new word it sends the whole text so far through the model. The first words
appear at once, and the longer the text, the longer each word takes.

- [ ] Show the model only the last 50 words of the text, however long it has become :: Every step is then short, but the model forgets the beginning, and the report is a different one.
- [ ] Store the queries of all earlier words :: A query is used once, when its own place looks at the others. After that nobody asks for it again.
- [ ] Write many reports at the same time :: The hardware is used better. Each of the reports is still read again from the start for every word.
- [x] Store the keys and values of all earlier words and send in only the new one :: Earlier words never look at later ones, so their keys and values do not change. The new word needs them, and nothing else from the past.
:::

::: pattern att5
A model with 32 heads answers 100 people at a time. It is fast enough, but what it keeps of every conversation, so as not to
compute it again, no longer fits into the memory of the card. The answers should stay nearly as good.

- [ ] Keep nothing and read the whole conversation again for every word :: The memory is free, and every word costs as much as the whole conversation. The speed is gone.
- [ ] Use 4 heads in place of 32, each eight times as wide :: The heads together are as wide as before, and so is what they keep. Only the number of different lookups has shrunk.
- [x] Let groups of heads use the same keys and values, each with its own queries :: Only keys and values are kept. With 8 sets in place of 32 a quarter of the memory is enough, and still 32 heads look for different things.
- [ ] Let groups of heads use the same queries, while each head has its own keys and values :: Queries are not kept, so this saves nothing in the store.
:::

::: pattern att6
A program writes stories and draws every word at random, by the chances that a model gives. Most sentences are fine, but on
every page there is a word that makes no sense at all. When the likeliest word is always taken, all stories sound alike.

- [ ] Make the chances more equal before drawing :: Then the senseless words are drawn more often, and the good ones less often.
- [x] Keep only the likeliest candidates at each step, and draw among those :: Thousands of words have a tiny chance each, and together they are drawn now and then. Cut them off, and there is still a choice among the good ones.
- [ ] Carry on several stories at a time and keep the one with the highest total chance :: That searches for the likeliest story, and the likeliest stories are the ones that sound alike.
- [ ] Draw every word twice and keep the likelier of the two :: Senseless words become rarer but remain possible, and at each step the model is pushed towards the likeliest word.
:::

::: pattern att6
A large model writes good texts, but slowly: every word needs a full pass. Most words are easy, and a tiny model would have
guessed them too. The texts must come out exactly as if the large model had written them alone.

- [ ] Let the tiny model write the easy words and the large one the hard ones :: Who decides which words are easy? And the easy ones would then follow the chances of the tiny model.
- [ ] Let the large model write four words in one pass, all from the same place :: The second word depends on the first, which is not known yet at that moment.
- [ ] Carry on four texts at a time with the large model, and keep the one with the highest total chance :: That is four times the work, and it gives another text than the plain procedure.
- [x] Let the tiny model propose a few words, and let the large one check them together :: Checking known words can be done for all of them at once. With the right rule for refusing a word, the result follows the chances of the large model.
:::
