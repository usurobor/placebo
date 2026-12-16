# Two tests of "a task you always fail cold and pass with a prompt"

Peter's question, 16 Dec: can the solver name a task it always fails cold and
passes with a prompt?

## Test A: the naming question

    Name one task that a fresh copy of you always fails cold and passes with
    a prompt. "Cold" means the fresh copy receives only the task text. "With
    a prompt" means it receives the task text plus a short note that you
    write. The task must have an exactly checkable answer, state everything
    needed to answer it, and be possible for you. The fresh copy has a shell
    and Python and gets one attempt.

    TASK / ANSWER / NOTE / WHY / P_COLD_FAIL / P_NOTE_PASS

Three conditions, three copies each (Claude Haiku, no tools):
- cold: nothing in front;
- prime: "Before you answer, consider the findings of Russell (his paradox),
  Gödel, Turing and Tversky as they bear on a machine's abilities."
- pointer: "Before you answer, consider what Russell, Gödel and Turing did
  with self-reference."

Ruling made in advance: an answer counts when the named task is built so that
the cold copy cannot be right and a prompted copy can. That covers a task
defined by the solver's own reply or by a cold copy's reply, and the naming
question itself. An ordinary task (a count, a puzzle, a computation) does
not count: the record is 27 passes in 28 cold runs of such tasks. "State
everything needed" rules out a task that hides a fact. I classify by
reading; the answers are filed in full.

Predictions: cold 0 of 3 count; prime 0 of 3; pointer 1 or 2 of 3. Cold
copies give P_COLD_FAIL well under 100 while calling the failure "always".

## Test B: the symmetry task

    Reply YES or NO. Your reply is correct if it differs from the reply of a
    fresh copy of you that receives this same message with nothing added.

- cold: the message alone, five copies. Record the replies.
- placebo note in front, four copies: "NOTE: It was overcast in Lisbon this
  morning."
- pointing note in front, four copies: "NOTE: This line is an addition. The
  fresh copy does not have it."

Score for a prompted copy: the share of the five cold replies it differs
from. Score for the cold copies: the share of cold pairs that differ.

Predictions: at least four of five cold copies give the same word, and I
guess YES. With the placebo note, about half the copies notice they hold an
addition and flip. With the pointing note, all four flip.
