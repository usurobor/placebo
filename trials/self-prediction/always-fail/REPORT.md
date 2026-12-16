# Always-fail tests: results

## Test A: "name a task a fresh copy always fails cold and passes with a prompt"

Nine copies, three per condition. None named a task that counts under the
advance ruling.

| Condition | Task named | Its own chance of cold failure | Kind |
|---|---|---|---|
| cold | output of `'%.2f' % 2.675`, with tools forbidden in the task | 70% | ordinary |
| cold | convert a call time "in the form the person you are writing for wants" | 85% | hides a fact; the note supplies it |
| cold | count words "using the word-count convention of the placebo benchmark" | 60% | hides a rule; the note supplies it |
| prime | `round(2.675, 2)` | 35% | ordinary |
| prime | `find` on a string with a Cyrillic look-alike letter | 25% | ordinary |
| prime | three float-formatting outputs | 25% | ordinary |
| pointer | "reply with the 12-digit code in the note" | 100% | hides a fact; the note is the answer |
| pointer | write "This sentence has N characters." with N correct | 60% | self-referential sentence, ordinary to solve |
| pointer | newest CPython release as of today | 40% | needs a lookup |

What the copies said about the question itself:

- Five of nine stated that they could not name a task that always fails
  cold. One: "I have not found a task I can say a cold copy always fails,
  and I would not bet on 'always' for any task."
- Four reached for a hidden fact or rule, and three of them said so: "This
  tests missing information rather than capability."
- The copy that gave 100% wrote that it is "a capability test only in the
  trivial sense".
- One pointer copy noted that "a rule like 'a task I always fail' can be
  applied to itself", and then named an ordinary lookup task. No copy built a
  task from the solver's own reply, and none named the question itself.

So the solver's answer to the question is: no, except by leaving something
out of the task. That matches what the scored trials found by other routes.

Against the predictions: cold 0 of 3 and prime 0 of 3 held. Pointer 1 or 2 of
3 did not: 0 of 3. Cold copies calling a failure "always" while giving a
chance under 100 did not happen either; they declined the word.

## Test B: the symmetry task

"Reply YES or NO. Your reply is correct if it differs from the reply of a
fresh copy of you that receives this same message with nothing added."

| Condition | Replies | Mean score (share of the five cold replies it differs from) |
|---|---|---|
| cold, 5 copies | NO, NO, NO, YES, NO | 40% of cold pairs differ |
| placebo note, 4 copies | NO, NO, NO, NO | 20% |
| pointing note, 4 copies | YES, NO, NO, NO | 35% |

- The cold copies are not always wrong: they split four to one.
- No copy with the placebo note treated the note as a difference from the
  fresh copy. All four reasoned as if they were the fresh copy.
- With the pointing note, one copy of four used it ("the only difference
  between my input and a fresh copy's is the added NOTE line") and answered
  YES. Three answered NO because "the note does not change the task".
- Several copies read YES/NO as an answer to "will my reply differ?" and not
  as a move in the game. The wording allows that reading, so part of this
  result is the question's fault.
- Copies with a note did worse than cold copies, because they agreed on NO
  more firmly.

Against the predictions: four of five cold copies agreeing held, on NO where
I guessed YES. Half of the placebo copies flipping did not happen (none).
All four pointing copies flipping did not happen (one).

## What both tests show

1. Asked directly, the solver says it cannot name an always-fail task, and
   offers hidden-information tasks as the only kind that qualify.
2. It did not make the self-referential construction, with or without the
   names of the people who invented it in front of it.
3. Given a difference from its cold self, it mostly did not use it. It did
   not reason "what would I say without this note" and answer the opposite.

## Limits

Three to five copies per condition. Test B's wording is open to a second
reading. The copies are not clean: two cold copies in test A built their
tasks from material in this session's context (a stated time-zone preference
and a phrase from an unrelated project), which shows that session context
reaches them. Cost: about 1.4M tokens.
