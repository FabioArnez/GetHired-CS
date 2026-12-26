Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern mod1
A model multiplies its output by a table of 24 fixed numbers, one for each hour of the day, worked out from last year's
records. On a laptop all is well. On the machine with a graphics card the model stops with a complaint about two devices, and
colleagues who load the saved file do not get the table.

- [ ] Make the table a trainable parameter of the model :: It would be moved and saved. But training would also change numbers that are meant to stay as they are.
- [x] Register the table with the model as state that is not trained :: It has to travel with the model and has to stay fixed. That is what a buffer is for.
- [ ] Copy the table to the right device in every forward pass :: That cures the first complaint, at the price of a copy in every pass. The table is still missing from the file.
- [ ] Put the model in evaluation mode before it is saved :: The mode changes how some layers behave. It has no influence on what is moved or saved.
:::

::: pattern mod1
A program builds one small network for each machine in a factory, in a loop, and keeps them as part of a large model. Training
runs without an error but improves the forecasts very little, and the saved file is much smaller than expected.

- [ ] Train longer, with larger steps :: More steps move the same few numbers. The size of the file hints that most of them are not known to the model.
- [ ] Give all the small networks the same starting values :: That would make them more alike. It does not make the model aware of them.
- [ ] Limit the size of the gradient before every step :: That helps when training blows up. Here most of the model does not move at all.
- [x] Keep the small networks in a container that registers them with the model :: A plain list hides them, so they are neither handed to the optimiser nor saved. One cause explains both symptoms.
:::

::: pattern mod2
A test set is worked through in groups of 100 pictures, and the last group has only 3. The program averages the errors of the
groups. With groups of 150 the same model on the same pictures gets a clearly different result.

- [x] Multiply the error of each group by its size, add up, and divide by the number of pictures :: The mean of the group means gives 3 pictures as much say as 100. Weighted by size, the result no longer depends on the grouping.
- [ ] Take the median of the group errors :: The median ignores unusual groups, but it still depends on how the pictures were grouped.
- [ ] Repeat the test many times and average the results :: Every repetition has the same uneven last group. An error that is always the same does not average out.
- [ ] Leave out the last group :: Then 3 pictures are never tested, and with groups of 150 they would be different ones.
:::

::: pattern mod2
You have written a new model and new code to train it. On the full data set the loss hardly falls. It may be the data, the
size of the model or a mistake in the code, and one attempt takes three hours.

- [ ] Double the size of the model and compare after three hours :: If the code is wrong, a larger model has the same mistake. You learn little, slowly.
- [ ] Collect more examples :: More data helps a model that memorises instead of learning. This one does not even manage to memorise.
- [x] Train on the same 8 examples again and again, and see whether the loss gets close to 0 :: Any working setup can memorise 8 examples within seconds. If this fails, the mistake is in the code.
- [ ] Stop as soon as the loss on held-out data has not improved for some epochs :: That decides when to end a run that works. It does not say why this one does not.
:::

::: pattern mod3
Sound recordings last between 1 and 60 seconds, and most are below 5. Each one is filled up with silence to 60 seconds, so that
they fit into one array. Training works, but it is slow, and nearly all the numbers that are processed are silence.

- [ ] Cut every recording to 1 second :: Then the filler is gone, and with it most of the data.
- [x] Fill up only to the longest recording of each batch, and put recordings of similar length together :: Lengths have to agree within a batch, not in the whole data set. Building each batch is the place to decide on its length.
- [ ] Mark the silent parts, so that they do not count in the average :: That makes the average right. The silence is still computed.
- [ ] Use batches of a single recording :: No filler is needed then, but the steps become noisy, and the hardware works on one recording at a time.
:::

::: pattern mod3
A model reads messages of 2 to 200 words in batches, with short messages filled up, and reports its mean error per word.
Batches that contain one very long message look far better than all others, although their messages are not easier.

- [ ] Give each batch the same weight when the epoch is averaged :: That concerns the average over batches. Here the number of a single batch is already wrong.
- [ ] Shuffle the messages before every epoch :: Then other batches will contain the long message, and those will look too good.
- [ ] Add the length of a message to its input :: The model may use it, but the calculation of the mean stays the same.
- [x] Add up the errors of the real words only, and divide by how many there are :: The filled-up places have an error of nearly 0 and are counted as words. One long message means many such places.
:::

::: pattern mod4
Only 4 examples fit into a batch. Each gradient therefore points somewhere else, and only on average is the direction right.
The model staggers more than it walks. Larger batches are not possible.

- [x] Step along a running average of the past gradients :: The random parts change from step to step and cancel in the average. What all gradients have in common remains.
- [ ] Shrink all parameters a little in every step :: That keeps the parameters small. The direction of each step stays as random as before.
- [ ] Limit the length of the gradient :: A limit guards against rare huge gradients. These are of ordinary length and point in different directions.
- [ ] Start with small steps and raise the step size slowly :: That makes the first steps careful. The staggering goes on for the whole run.
:::

::: pattern mod4
A run goes well for thousands of steps. Then one unusual batch produces a gradient a thousand times larger than normal, and
after that single step the model is useless.

- [ ] Use a step size a thousand times smaller for the whole run :: That batch would be harmless, and so would all the others: the model would hardly learn.
- [ ] Average the gradient with the previous ones :: A value a thousand times too large dominates the average, and then stays in it for many steps.
- [x] Scale the gradient down whenever its length exceeds a limit :: Ordinary steps stay below the limit and are unchanged. Only the rare one is shortened, and it keeps its direction.
- [ ] Start with small steps and raise the step size slowly :: That protects the beginning of a run. This happens in the middle of it.
:::

::: pattern mod5
Each X-ray was judged by five doctors, and often they do not agree: three votes for one finding, two for another. The model
gives one score per finding. Its training should reflect how sure the doctors were.

- [ ] Take the finding with the most votes as the right answer :: Then a case of three against two is taught with the same certainty as one of five against none.
- [ ] Take the squared difference between the scores and the numbers of votes :: Scores can be any number, and only their differences matter for the chances. This would force them to look like counts.
- [ ] Leave out all pictures on which the doctors disagree :: The doubtful cases are the ones the model should learn to be unsure about.
- [x] Compare the model's chances with the shares of the votes, in a loss that takes chances as targets :: Votes of 3 and 2 become the target 0.6 and 0.4. The loss is lowest when the model gives exactly these chances.
:::

::: pattern mod5
The pictures are so large that only 2 fit into a batch. The model rescales each channel by the mean and spread of the current
batch. Training is restless, and the results on single pictures are worse than those seen in training.

- [ ] Rescale by the running averages of past batches during training as well :: Then the layer lags behind weights that change in every step. The averages are meant for the time after training.
- [x] Compute mean and spread within each picture, not over the batch :: A mean over 2 pictures depends strongly on which 2 they are. Within one picture there are many values, and a single picture is treated in the same way as in training.
- [ ] Average the loss over more batches before you report it :: The curve looks smoother, but the model itself is still trained with these unreliable numbers.
- [ ] Leave out the division by the spread and subtract the mean only :: The mean of 2 pictures is as unreliable as before.
:::

::: pattern mod6
Memory allows 8 examples at a time, but training should behave as with 64. Someone runs 8 groups of 8, lets their gradients add
up and then takes one step. It works in principle, but with the settings meant for 64 the model blows up.

- [ ] Take a step after each group of 8 :: That is training with 8: eight noisy steps in place of one.
- [ ] Clear the gradients after each group :: Then only the last group would count when the step is taken.
- [x] Divide the loss of each group by 8 before the backward pass :: Each group reports a mean. Eight means that are added up give a gradient eight times as large as the mean over 64.
- [ ] Switch off the recording for the first 7 groups to save memory :: Without the recording these groups give no gradient at all, and the step would rest on 8 examples.
:::

::: pattern mod6
A model of 40 layers, written by somebody else, returns `nan` for certain inputs. You want to know in which layer the numbers
first get out of hand, and you do not want to change its code.

- [ ] Limit the length of the gradient before every step :: That acts on the backward pass. Here the forward pass already returns `nan`, and you would still not know where.
- [ ] Copy the code of the model and add a print after every layer :: That works, but it means 40 changes in a copy that ages as soon as the original is changed.
- [x] Attach a function to every layer that notes the largest value of its output, run one such input, and take the functions off again :: PyTorch calls such functions after each layer has run. The code stays as it is, and the first layer with a huge value is the place to look.
- [ ] Freeze the layers one after the other, and see when the `nan` disappears :: Freezing decides who gets a gradient. The forward pass computes the same numbers as before.
:::
