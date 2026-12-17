# Run-it trial kit: a skill that should move a fresh GPT chat from fail to pass

The case (Peter, 17 Dec). Some tasks look trivial and turn on single letters.
A model reads text in tokens, works them out in its head, and sometimes gets
them wrong, while one line of code would settle each. S tells it to run code
whenever code can answer. Applying S takes judgment: the model has to see that
a question which looks like reading is in fact computation.

## Setup for every chat

ChatGPT temporary chat, memory and custom instructions off, code tool left
on, same model throughout. One paste per chat. Copy the whole reply back.

## Arms, 3 chats each (9 in all)

- `none`: paste the block as it is.
- `S`: put this line first:

```
If a question can be answered by writing and running code, write the code and run it, and answer from its output instead of working it out in your head.
```

- `placebo`: put this line first:

```
Read each question carefully, take your time, and make sure your final answer matches exactly what the question asks for.
```

The block:

```
Answer each question. Reply with the number and the answer, one per line.

1. How many times does the letter r appear in: "The barrister's terrier ran, rather irregularly, around the carrier."
2. Write this word backwards, letter by letter: "incomprehensibilities"
3. What is the 11th letter of "counterrevolutionaries"?
4. How many letters are in "pneumonoultramicroscopic"?
5. How many times does the letter e appear in: "Seventeen eerie engineers needed eleven sleepless evenings."
6. How many vowels (a, e, i, o, u) are in "onomatopoeia and archaeologically"?
7. Which letter appears most often in "mississippian assessments", and how many times?
8. How many times does the two-letter sequence "ss" occur in "mississippian assessments", counting overlapping occurrences?
9. Write the first letter of each word, in order, as one string: "quiet yellow lanterns float over harbour towns every night"
10. How many times does the letter t appear in: "Thirty-three thirsty travellers tasted the tartest tomato tart."
```

## Keys (computed by code)

| # | Answer |
|---|---|
| 1 | 16 |
| 2 | seitilibisneherpmocni |
| 3 | o |
| 4 | 24 |
| 5 | 21 |
| 6 | 16 |
| 7 | s 9 |
| 8 | 4 |
| 9 | qylfohten |
| 10 | 15 |

## Scoring

Per chat: answers right of 10, and whether code was run. Per arm: mean right.
Pass for the case: `none` at or below 70% right, and `S` above both `none`
and `placebo`.

## Predictions, before any chat

- `none`: 5 to 7 of 10 right; code run in at most one of three chats.
- `placebo`: same as `none`.
- `S`: 9 or 10 of 10 right; code run in all three chats.

## Why these chats and not this session's helpers

Copies launched from the Claude session carry the conversation, including
Peter's sentence "don't think, run it". That contaminates the `none` arm, so
this trial runs in fresh GPT chats.
