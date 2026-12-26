Items for the mixed "which pattern?" practice. Each belongs to the lesson named after `::: pattern`.

::: pattern gen1
A model reads short messages from customers. It knows a row of numbers for each of 40 000 words, yet one message in five
contains a word that is not among them: typing errors, new product names, words that were glued together. Much longer inputs than
today's would be too slow.

- [ ] Give the model a row for each of 400 000 words :: Most of the new rows would hardly ever be trained, and the next typing error is still missing.
- [ ] Feed the messages letter by letter :: Then nothing is unknown any more. But the inputs become several times longer, which is what must not happen.
- [x] Build the table from frequent parts of words, found by joining common neighbours again and again :: Frequent words stay in one piece, and an unknown word falls apart into a few known parts. The inputs hardly get longer.
- [ ] Leave out the unknown words and average the others :: The unknown word is often the one that matters, such as the name of the product.
:::

::: pattern gen1
A grey X-ray has 1024 by 1024 pixels, and the answer is one verdict for the whole picture. The model compares every element of its
input with every other one. Fed pixel by pixel, it runs out of memory at once. Fine cracks must stay visible.

- [x] Cut the picture into squares of 32 by 32, make one vector of each, and let a trained extra vector collect the verdict :: 1024 elements in place of a million, and all pixels are still there. The extra vector decides for each picture what to look at.
- [ ] Shrink the picture to 32 by 32 pixels and feed these one by one :: That also gives 1024 elements. But each is the average of 1024 pixels, and the cracks are gone.
- [ ] Keep one trained row of numbers for every square that can occur :: Hardly any square occurs twice, so nearly every new picture would consist of unknown squares.
- [ ] Reshape the picture to 1024 rows of 1024 numbers and call each row a square :: These are strips one pixel high. A reshape alone does not bring the pixels of a square together.
:::

::: pattern gen2
A model reads the log of a machine minute by minute and carries 64 numbers along. Whether a reading is dangerous depends on a switch
that was set 500 minutes ago. The model reacts well to the last few minutes and behaves as if it had never seen the switch.

- [ ] Carry 512 numbers along and update them in the same way :: More numbers, and all of them fade at the same rate. After 500 steps nothing of the switch is left in any of them.
- [ ] Limit the length of the gradient before each step :: That protects against gradients that are too large. The one that should reach the switch is far too small.
- [ ] Read the log in shuffled order, so that the switch is sometimes close :: Then the model can no longer tell what came first, and in use the log arrives in order.
- [x] Let the input decide at every step how much of the old numbers is kept and how much is overwritten :: Where the kept share is 1, the switch and its gradient pass 500 steps unharmed. Fading is no longer forced by the update.
:::

::: pattern gen2
A translation service covers 12 languages. One network that is good at all of them has to be so large that the answers come too
late, since each word passes through all of it. Memory is not a problem.

- [ ] Train 12 networks and average their outputs for each word :: Then each word causes 12 times the work, and most of the networks do not know its language.
- [x] Put several networks side by side, and let a small layer send each word to the best one or two :: What is stored grows with the number of networks, and the work for a word only with the number that is chosen.
- [ ] Freeze the large network and add a small trained correction for each language :: That saves memory in training. Each word still passes through the whole large network.
- [ ] Use one network of half the width :: It is faster, but it can store less, and that was the reason for the size.
:::

::: pattern gen3
A model with billions of numbers writes good letters. Thirty law firms each want it to write in the style of their own house, and
each has a few hundred examples. There is room for one full copy of the model, not for thirty.

- [ ] Train one copy further on the examples of all firms together :: Then all of them get the same mixture of thirty styles.
- [ ] Train only the last layer again, one for each firm :: This needs little room, but it can only recombine what the layers below deliver. There is a small change that reaches every layer.
- [x] Leave the model as it is, and train for each firm a pair of thin tables whose product is added to the large ones :: A change of style is likely to be simple, so few numbers can describe it. One copy serves everybody, with thirty small additions.
- [ ] Put thirty networks side by side and send every word to one of them :: That saves work for each word but stores thirty networks.
:::

::: pattern gen3
A network that steers a robot by camera works well. It should now also use a distance sensor, for which new layers are added in the
middle. From the moment they are put in, the robot drives into walls, and it takes days of training to get back to where it was.

- [ ] Train everything with a much smaller step size :: The damage is there before the first step. Smaller steps only make the way back longer.
- [x] Multiply the output of the new layers by a trained number that starts at 0 :: At first the robot drives exactly as before. The number gets a gradient at once, and as soon as it moves, the new layers learn too.
- [ ] Set all weights in the new layers to 0 :: The old behaviour is kept, but the gradient of each of these layers passes through the others. With zeros everywhere, almost nothing can start to move.
- [ ] Freeze the new layers until the rest has adapted :: Then the network has to learn to live with random numbers, and the sensor contributes nothing.
:::

::: pattern gen4
A model squeezes drawings of chairs into 10 numbers and rebuilds them nearly perfectly. To get new chairs, somebody feeds 10 random
numbers into the second half of the model. Most of the results are scribbles.

- [ ] Squeeze the drawings into 100 numbers :: The rebuilt chairs may get even better. But there is more empty space between the known ones, and random numbers miss them more often.
- [ ] Train longer, until the rebuilt chairs are perfect :: The goal of that training is already reached. It says nothing about numbers that belong to no drawing.
- [ ] Take the 10 numbers of a real chair and add a tiny random amount :: That gives a chair, but nearly the same one. The question was how to get new ones.
- [x] Let the first half give a centre and a spread, draw the numbers from them, and charge for being far from a standard bell curve :: The second half then learns to handle whole regions, and these regions lie where the random numbers are drawn later.
:::

::: pattern gen4
A network predicts the mean and the spread of a travel time. A program draws a time at random from this bell curve and works out what
the delay costs. The network is to be trained on that cost, but no gradient arrives at its two outputs.

- [x] Draw a standard random number first, and compute the time as mean plus spread times that number :: The randomness becomes an input that needs no gradient. From the time back to the mean and the spread there are only a sum and a product.
- [ ] Use the mean in place of a random time :: Then the mean gets a gradient. But the spread plays no part in the cost any more and cannot be learned.
- [ ] Draw 1000 times and average the cost :: The average is less noisy. Each single draw is still a point where the way back ends.
- [ ] Detach the random time before the cost is computed :: Detaching cuts the connection. Here the connection is missing and has to be made.
:::

::: pattern gen5
You have 50 000 photos of landscapes and want a program that invents new ones with sharp details. It may take a few seconds for each.
A first attempt, a network that turns random numbers into a photo in one go and is trained with squared error, returns the same grey
blur every time.

- [ ] Train the same network with ten times as many photos :: Random numbers do not say which photo is wanted, so the best answer is the average of all. More photos make a better average.
- [ ] Let the network look up the most similar photo and return it :: That is sharp, but it is not new.
- [x] Train a network to find the random part in half-spoiled photos, then start with pure random numbers and clean them in many small steps :: Each small step has a clear answer, and step by step one photo wins. The time it takes is allowed here.
- [ ] Average the outputs of several such networks :: An average of blurs is a blur.
:::

::: pattern gen5
For its training, a program spoils pictures in 1000 small steps, each of which shrinks the picture a little and adds fresh random
numbers. An example for step 800 takes 800 rounds. Preparing the examples takes longer than the training itself.

- [ ] Store every picture at all 1000 steps on disk :: A thousand copies of the data set, and in every epoch the same random numbers. There is a way without storing anything.
- [ ] Train on the first 50 steps only :: Those are quick to make. But the network never sees heavily spoiled pictures, and these are where generating begins.
- [ ] Add the same random numbers in all 800 rounds, so that they can be multiplied by 800 :: Equal amounts never cancel each other, as independent ones do in part. The pictures would be spoiled far too much.
- [x] Work out in advance how much of the picture is left after each step, and mix picture and random numbers once :: The shrinking factors multiply, and many independent random amounts add up to a single one. Two numbers per step say it all.
:::
