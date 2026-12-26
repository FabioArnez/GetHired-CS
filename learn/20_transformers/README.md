+++
title = "Transformers"
summary = "Attention from one lookup to a full model: heads, masks, blocks, positions, fast generation, choosing the next token."
part = "tensors"
+++

The transformer is the model that interviewers ask for most, and it is built from a few small ideas. These lessons take
them one at a time: a lookup that mixes in place of picking, several lookups side by side and rules about who may look at
whom, blocks that add to their input, ways to tell positions apart, a memory that makes generation fast, and the choice of
the next token. Each idea is worked out on numbers small enough for paper. The gym exercises then ask for the real module.

You need tensors and their axes, modules and the training loop from the earlier lessons of this part. Go through the first
two lessons in order, because all the others build on them. No knowledge of language models is assumed.
