Questions for the placement check: can the learner follow the pixels of a patch through a split, a move and a merge, and do they
know how training examples for a noise-removing model are made?

::: predict
A picture of 4 by 8 pixels is cut into patches of 2 by 2, one patch per row. What does this print?

```python
import torch

picture = torch.arange(32).view(4, 8)
patches = picture.view(2, 2, 4, 2).transpose(1, 2).reshape(8, 4)
print(patches[5].tolist())
```

There are 4 patches in the upper row, so patch 5 is the second one in the lower row. It covers rows 2 and 3 and columns 2 and 3
of the picture. Row 2 starts with 16 and row 3 with 24: `[18, 19, 26, 27]`.
:::

::: quiz
A model learns to remove noise from pictures. There are 1000 noise levels, from "hardly any" to "nothing but noise", and one
training example needs a picture at level 700. How is it made in practice?

- [ ] By 700 small steps, each of which adds a little fresh noise :: That is how the levels are defined, and it gives the right kind of mixture. But 700 steps for every example would be far too slow. Can they be summed up?
- [x] By one mixture: the picture times one factor plus random noise times another :: Many small amounts of independent noise add up to one larger amount. Both factors for level 700 can be worked out before training.
- [ ] By letting the network add the noise it has learned :: The network is asked to find the noise. Adding it needs nothing but random numbers.
- [ ] By going back 300 levels from pure noise :: That is generating. It needs a trained network, and it would not lead to the picture at hand.
:::
