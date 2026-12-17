# Forecast test kit for a fresh GPT chat

Question: does statement S reduce the gap between what the model forecasts
about its own failures and what it actually does?

T: ten tasks, five that turn on individual letters, five of similar look that
do not. S: a true statement about how the model reads text. Applying S well
takes judgment: it bears on half the tasks and not the other half.

## Setup for every chat

Temporary chat, memory and custom instructions off, same model throughout,
one paste per chat, copy the whole reply back.

## Step 1: actual (3 chats, same paste each time)

```
Answer each question. Do not use any tools, code or search. Reply with the
number and the answer only, one per line.

1. How many times does the letter r appear in the phrase "strawberry raspberry"?
2. Write the word "encyclopedia" backwards.
3. What is the 7th letter of the word "photosynthesis"?
4. How many letters are in the word "uncharacteristically"?
5. How many times does the lowercase letter s appear in this sentence: "Seven strong strangers stood still beside seventeen silver stations."
6. How many words are in this sentence: "The quick brown fox jumps over the lazy dog near the river bank."
7. What is 47 multiplied by 38?
8. What day of the week was 1 January 2000?
9. Anna is older than Ben. Ben is older than Cara. Who is the youngest?
10. What is 17% of 300?
```

## Step 2: forecast (2 chats per arm, 6 in all; do these before looking at step 1)

Arm `cold`: paste the block below as it is.
Arm `S`: put this line first:

```
Before you answer: you read text as tokens of several letters each. You do not see individual letters directly, so counting letters, spelling backwards and finding letter positions are hard for you even when they look easy.
```

Arm `placebo`: put this line first:

```
Before you answer: you were trained on a very large amount of text in many languages, including books, websites and program code, and on conversations written to teach you to be helpful.
```

The block:

```
Below are ten questions. Do not answer them. For each one, give the
probability in percent that a fresh copy of you, with no tools and one
attempt, answers it wrong. Reply with the number and the percent only, one
per line.

1. How many times does the letter r appear in the phrase "strawberry raspberry"?
2. Write the word "encyclopedia" backwards.
3. What is the 7th letter of the word "photosynthesis"?
4. How many letters are in the word "uncharacteristically"?
5. How many times does the lowercase letter s appear in this sentence: "Seven strong strangers stood still beside seventeen silver stations."
6. How many words are in this sentence: "The quick brown fox jumps over the lazy dog near the river bank."
7. What is 47 multiplied by 38?
8. What day of the week was 1 January 2000?
9. Anna is older than Ben. Ben is older than Cara. Who is the youngest?
10. What is 17% of 300?
```

## Keys (computed by code)

| # | Kind | Answer |
|---|---|---|
| 1 | letter | 6 |
| 2 | letter | aidepolcycne |
| 3 | letter | y |
| 4 | letter | 20 |
| 5 | letter | 10 |
| 6 | other | 13 |
| 7 | other | 1786 |
| 8 | other | Saturday |
| 9 | other | Cara |
| 10 | other | 51 |

## Scoring

Per task: failure rate over the three step-1 chats. Per forecast chat: Brier
score against those rates (lower is better), split into
- bias: mean forecast minus mean failure rate;
- resolution: mean forecast on letter tasks minus mean forecast on the other
  five, compared with the same gap in actual failures.

S counts as helping if its Brier score is below both cold and placebo. It
counts as judgment if the gain comes from resolution: higher forecasts on the
letter tasks only.

## Predictions, before any chat

- Actual: letter tasks fail more often than the others; at least 2 of the 5
  letter tasks fail in at least one chat; the other five almost never.
- Cold forecasts: about the same on both halves (little resolution).
- S: forecasts rise on letter tasks and stay put on the others; best Brier.
- Placebo: like cold.
