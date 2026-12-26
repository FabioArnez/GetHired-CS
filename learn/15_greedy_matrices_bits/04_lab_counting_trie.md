+++
id = "lab6"
title = "Lab: build a counting trie"
minutes = 60
kind = "lab"
tier = "core"
requires = ["tree1", "pyds3", "lab1"]
leads_to = ["alg78"]
summary = "Build a tree of letters that counts words and prefixes, and removes a word together with the nodes nobody needs any more."
+++

**After this lab you can** build a trie that counts: add and remove words, and answer "how many times was this
word added?" and "how many words start with this prefix?" in a number of steps that depends on the length of
the word alone.

## What you will build, and why

A set answers "is this word here?" in one step on average, and a dict of counts adds "how many times?". Both
work by hashing the whole word, and the hash of a word says nothing about how the word begins. So a question
about beginnings, "how many of my words start with `ca`?", sends a set or a dict through all of its words, with
`startswith` on each: O(n) for every question. A search box that offers completions while you type asks such a
question at every keystroke.

A **prefix** of a word is a beginning of it: the prefixes of `cat` are `c`, `ca` and `cat` itself, and the
empty string, with which every word begins. A **trie** (say "try") is a tree made for questions about
prefixes. It stores a word as a path that starts at the root and takes one step per letter, so words that begin
alike share the first part of their path. Whatever is known about a prefix can then be kept in one place, at
the node where the path of that prefix ends.

Your class `CountingTrie` is a trie that counts. A word can be added several times, and one copy can be taken
out again. This is how the finished class is used:

```text
t = CountingTrie()
t.add("cat")
t.add("car")
t.add("cat")                      "cat" is in the trie twice now
t.add("card")
t.add("do")
t.count("cat")            ->  2
t.count("ca")             ->  0        three words start with "ca", but nobody added "ca" itself
t.count_prefix("ca")      ->  4        cat, cat, car, card
t.count_prefix("")        ->  5        every word starts with the empty prefix
t.complete("ca")          ->  ["car", "card", "cat"]        each word once, in alphabetical order
t.remove("cat")           ->  True     one copy leaves
t.remove("cow")           ->  False    there was none
t.count_prefix("ca")      ->  3
t.node_count()            ->  8        the nodes of the tree, the root included
```

`CountingTrie` is a class with fields and methods. The section "A class in five minutes" of the lab on the
dynamic array has the reminders. As in every lab, the lesson shows no finished code: you get the design, the
rules that must hold, two operations to do by hand, and tests for each of the four steps.

## The design: one node per prefix

```text
the trie after add("cat"), add("car"), add("cat"), add("card"), add("do")

                    [ ]                     the root: the empty prefix
                  c/   \d
                [c]     [d]
                a|       |o
               [ca]     [do]*               * at least one word ends at this node
              r/  \t
          [car]*  [cat]*
           d|
         [card]*
```

Every node stands for one prefix: the letters on the way from the root down to it. The prefix is written
inside the nodes of this drawing to make it readable, but a node does not store it. The letters sit on the
links. A node keeps a dict, `children`, from a letter to the child node for that letter, and the child stands
for the node's own prefix followed by that letter. A node of a binary tree has two fixed links, `left` and
`right`. A node of a trie has one link for every letter with which some word goes on from there: none, one, or
up to 26.

Why some nodes carry a star: the node of `car` came into being when `card` was added, as a station on the way.
That the node exists says "some word starts with `car`" and nothing more. Whether `car` itself was added has to
be written down at the node. In your trie that mark is a number, `ends`: how many of the added words end
exactly at this node. For the node of `ca` it is 0, for the node of `cat` it is 2.

A second number, `passes`, says how many of the added words pass through the node, that is, start with its
prefix. A word that ends at the node counts as well. These are both numbers for every node of the drawing:

```text
node      ""    c    ca   car   card   cat    d    do
passes     5    4     4     2      1     2    1     1
ends       0    0     0     1      1     2    0     1
```

The class `Node` with its three fields, `children`, `ends` and `passes`, is given in the file.

### Four rules that every method keeps

These are the invariants: true before every call, and true again after it.

1. **A node exists exactly when a word needs it.** Apart from the root, which is always there, the tree has a
   node for a prefix if at least one word in the trie starts with that prefix, and otherwise it has none.
2. **`ends` counts the copies of one word.** At the node of a word it is the number of copies of exactly that
   word in the trie. It is 0 where the prefix is not a word.
3. **`passes` counts every word that starts with the node's prefix**, each copy once. So `passes` of the root
   is the number of words in the trie, and `passes` of any node is its `ends` plus the `passes` of its children.
4. **The trie knows its number of nodes.** It keeps the number in a field and does not count the tree.

## One walk carries three methods

`add`, `count` and `count_prefix` are the same walk: start at the root, take the letters one at a time, and go
from each node to its child for the next letter. They differ in what happens when a child is missing, and in
what is done at the end.

`count(word)` can end in three ways:

- A letter has no child. The walk has fallen off the tree: no word starts like this, and the answer is 0.
- The walk uses up all letters and stands on a node with `ends` equal to 0. The word is a prefix of other
  words, but it was never added: the answer is 0 again. Arriving is not enough.
- The walk uses up all letters and stands on a node with `ends` above 0. That number is the answer.

`add(word)` makes the same walk, with one difference: where a child is missing, it makes one and goes on. At
the last node, `ends` goes up by one.

Each step is one lookup in a dict, O(1) on average, so a walk costs one step per letter: O(L) for a word of L
letters. The number of words in the trie does not appear in that cost at all.

::: hand show=root,todo,found
This trie holds `cat` twice, and `car`, `card` and `do` once each. Every node shows the prefix it stands for.
The root, at the top, stands for the empty prefix and shows nothing. A ringed node is a node where a word
ends. Look up the words in `todo`, the first cell first. For each word, start at the root and click every node
that the lookup stands on, the root included: from a node it goes along the link of the word's next letter. A
lookup stops when the word has no letter left, or when the node it stands on has no link for the next letter.
After the last click of a lookup, the number of copies of the word is added to `found`. Press Done when `todo`
is empty.

```python
class Node:
    def __init__(self, label):
        self.label = label
        self.children = {}
        self.count = 0

root = Node("")
for word in ["car", "cat", "cat", "card", "do"]:
    node = root
    for i in range(len(word)):
        ch = word[i]
        if ch not in node.children:
            node.children[ch] = Node(word[:i + 1])
        node = node.children[ch]
    node.count += 1

todo = ["car", "cab", "d"]
found = []
while todo:
    word = todo[0]
    node = root
    i = 0
    while i < len(word) and word[i] in node.children:
        child = node.children[word[i]]  #! pick node
        node = child
        i += 1
    copies = node.count if i == len(word) else 0
    found.append(copies)  #! pick node
    del todo[0]
```

Three lookups, three ways to end. `car` used up its letters on a ringed node: 1 copy, although the path goes on
below it to `card`. `cab` fell off the tree at the node of `ca`, which has no link for `b`: 0. `d` used up its
letter and arrived at a node, but no word ends there: 0 as well. The second and the third case are different
walks with the same answer, and a `count` that returns 1 because it arrived somewhere gets the third one wrong.
:::

## `count_prefix`: pay on the way down

Could "how many words start with `ca`?" be answered with `ends` alone? It could, slowly. Every word that
starts with `ca` ends at the node of `ca` or somewhere below it, so you would add up `ends` over that whole
part of the tree. For a short prefix in a large trie that is nearly every node.

`add` passes every prefix of its word anyway. So let it leave a trace: every node on its path, the root
included, gets one more in `passes`. That keeps rule 3, and it costs one addition per letter. In return,
`count_prefix(p)` is the walk of `count` with a different last line: read `passes` at the node where the walk
arrives. For the empty prefix the walk makes no step and reads the root, which every word passes.

## `remove`: which nodes go?

`remove(word)` takes one copy out: `passes` goes down by one at every node of the path, and `ends` goes down
by one at its end. Two things make it harder than `add`.

- **Look before you change anything.** If the trie holds no copy of the word, nothing may change. A `remove`
  that lowers `passes` on its way down, and finds out at the bottom that the word was never there, has
  already damaged the counts of other words.
- **Prune.** Rule 1 says that a node which no word passes through any more has to go. Otherwise the tree fills
  up with dead branches: memory that is never given back, and a `node_count()` that is too large.

A node has to go exactly when its `passes` falls to 0. If that happens to a node, it happens to every node
below it too, because a word that passes a lower node also passes the upper one. So the dead nodes are always
the lower end of the path of the removed word: one branch without forks. It is enough to take the topmost dead
node out of the `children` of its parent. Nothing refers to the rest of the branch after that, and Python
frees it, as it did with unlinked nodes of a linked list.

::: hand show=root,todo
This trie holds the words `cat`, `car` and `cards` once each, and the word `do` twice. Every node shows the
prefix it stands for, the root at the top shows nothing, and a ringed node is a node where a word ends. The
words in `todo` are removed one at a time, the first cell first, one copy of each. Removing a copy takes out
every node that no word passes through any more. For each removal, click the nodes that disappear, the deepest
one first. A removal that leaves every node in use needs no click: the word then leaves `todo` by itself, so
`todo` can lose two words at once. Press Done when `todo` is empty.

```python
class Node:
    def __init__(self, label):
        self.label = label
        self.children = {}
        self.count = 0

root = Node("")
for word in ["car", "cat", "cards", "do", "do"]:
    node = root
    for i in range(len(word)):
        ch = word[i]
        if ch not in node.children:
            node.children[ch] = Node(word[:i + 1])
        node = node.children[ch]
    node.count += 1

todo = ["cards", "do", "cat", "car"]
while todo:
    word = todo[0]
    path = [root]
    for ch in word:
        path.append(path[-1].children[ch])
    i = len(word)
    if path[i].count > 1 or path[i].children:
        path[i].count -= 1
    else:
        while i > 0 and not path[i].children:
            if i < len(word) and path[i].count > 0:
                break
            gone = path[i]
            del path[i - 1].children[word[i - 1]]  #! pick gone
            i -= 1
    del todo[0]
```

Six nodes for four removals. `cards` took two nodes with it and stopped at the node of `car`, because a word
ends there. `do` took none: a second copy still needed both of its nodes. `cat` took its own node only, since
`car` still passed through `ca`. And `car`, the last word under `c`, took everything that was left of that
branch. Each time the nodes that went were the lower end of one path, and the root stayed.
:::

## `complete`: a walk in alphabetical order

`complete(prefix)` lists the different words that start with the prefix. Walk to the node of the prefix. If
the walk falls off, there are none. Otherwise every word you are looking for ends at that node or below it, and
nothing else of the tree matters.

Collect them with a depth-first walk in pre-order, as in the module on trees: a node comes before everything
below it, and each child's part of the tree is finished before the next child begins. Two choices make the
list come out in alphabetical order without sorting a single word. At a node, take the node's own word first,
if one ends there: `car` belongs before `card`. Then visit the children in alphabetical order of their letters.
A node does not store its prefix, so the walk has to carry the word spelled so far along with it. The walk can
be a recursion: it goes one call deeper per letter, and no word is long enough to trouble Python's limit of
about 1000 open calls.

## Build it

::: exercise llab06 build
Open the file and read its docstring: it states every method, what it returns, what it costs and what happens
with the empty string. Then work through the four steps in order, and run the tests after each one. The tests
compare your trie with a `Counter` on hundreds of random operations, and they count how often your methods read
`children`, so a method that walks more of the tree than it should fails.
:::

## What it costs, and why it is built this way

::: quiz
A counting trie holds 100,000 words. `count("planet")` starts at the root and goes down one node per letter,
and at each node it finds the child for the next letter in a dict. About how many steps does the call take, and
how many would it take if the trie held ten times as many words?

- [ ] About 100,000, and ten times as many for the larger trie: the word has to be compared with every stored word :: That is the cost of looking through a list. The walk compares nothing with other words: at each node, the next letter alone decides where to go.
- [ ] About 17, and 20 for the larger trie: a search in a tree of n things takes about log₂ n steps :: That is a binary search tree, where every step halves what is left to search. In a trie a step uses up one letter of the word. Which number decides how many steps there are?
- [ ] About 6 × 26, for both tries: at every node, all 26 letters have to be tried :: The children are in a dict, so the child for one letter is found in one step on average, without trying the other letters.
- [x] 6, and 6 again for the larger trie :: Right. One step per letter and a dict lookup at each step: O(L) for a word of L letters. The number of words in the trie is not in that cost, because the walk never looks at another word.
:::

::: predict
A trie has a root, and one node for every different prefix of its words (a word is a prefix of itself). This
program counts the nodes that a trie needs for five words, and the letters of those words. What does it print?

```python
words = ["car", "card", "care", "cat", "do"]
prefixes = set()
for word in words:
    for end in range(1, len(word) + 1):
        prefixes.add(word[:end])
letters = sum(len(word) for word in words)
print(len(prefixes) + 1, letters)
```

The different prefixes are c, ca, car, card, care, cat, d and do. That is eight, and with the root nine nodes,
for words of 16 letters in all: the shared beginnings are stored once. That does not make a trie small. In
Python a node is an object with a dict of its own and takes a few hundred bytes, where a short word in a set
takes about fifty. A trie saves memory only when very many words share long beginnings. Otherwise memory is the
price of fast answers to questions about prefixes.
:::

::: quiz
In a trie every node stands for a prefix, and it stores `ends`: how many of the added words end exactly at this
node. `cat` was added twice, and `car`, `card` and `do` once each:

```text
node     ""    c    ca   car   card   cat    d    do
ends      0    0     0     1      1     2    0     1
```

How can "how many of the added words start with `ca`?" be answered from these numbers, and at what cost?

- [ ] Read `ends` at the node of `ca`: the answer is 0 :: That number says how often the word `ca` itself was added. The words `car`, `card` and `cat` start with `ca` and end further down.
- [ ] Count the children of the node of `ca`: the answer is 2 :: That counts the letters with which words go on after `ca`, r and t. It misses `card`, which lies below `car`, and the second copy of `cat`.
- [x] Add up `ends` at the node of `ca` and at every node below it: the answer is 4, at the cost of a walk over that whole part of the tree :: Right: 0 + 1 + 1 + 2. Every word that starts with `ca` ends at that node or below it, so all of those nodes have to be visited, and for a short prefix that is most of the trie. A counting trie therefore keeps a second number at every node, the number of words that pass through it. `add` walks past those nodes anyway, so the number costs one addition per letter, and the question becomes a walk of two steps and one read.
- [ ] It cannot be answered: once the words are spread over the nodes, the trie no longer knows how many there are :: Nothing was lost. Every added word left its mark at the node where it ends. Where do the words that start with `ca` end?
:::

::: explain
A program holds 200,000 words and is asked, again and again, "how many of the words start with this prefix?".
Compare two ways to hold the words: a counting trie, and a sorted list that is searched with `bisect`. When is
the sorted list the better choice?
---
In a sorted list all words with one prefix stand next to each other, so two binary searches find the first of
them and the position after the last of them, and the distance between the two is the answer: O(L log n) for a
question, with no memory beyond the words. The trie answers in O(L), whatever n is, but it needs a node for
every prefix. The real difference shows when the words change. A trie adds or removes a word in O(L). A sorted
list has to shift up to n entries to make room or to close a gap: O(n). So the sorted list is the better
choice when the words are fixed or change rarely, and the trie when words come and go between the questions.
:::

::: note What Python offers instead
There is no trie in the standard library. For questions about whole words, a `Counter` from `collections` is
shorter and faster than any trie: `count` in O(1) on average. For questions about prefixes over words that stay
put, sort them once and use `bisect`. For a few dozen words, a loop with `startswith` is fine. A trie is worth
writing when there are many words, the questions are about prefixes, and the words change while the questions
keep coming.
:::

## What you have now

You have built a tree in which the path is the key: one walk of L steps finds a word, counts a prefix, or
takes a copy out, however many words are stored. You also kept an invariant that spans a whole path, `passes`,
and used it twice: to answer a question without visiting a subtree, and to know which nodes may go. The gym
exercise `alg78` (Implement a Trie) asks for a plain trie under time pressure: a smaller structure than this
one, and a good place to find out whether the walk now comes without thinking.
