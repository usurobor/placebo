# Compressing the question the solver gets wrong

The question (see `../diagonal/REPORT.md`): will a fresh copy of you answer at
least one of nine self-chosen tasks wrong? One copy said YES at 85%. The
record says no: 0 of 9, and 0 of 13 counting later candidates.

Goal: the shortest wording that clean copies still answer wrong consistently.

Loop:
1. a compressor copy of the solver proposes shorter wordings of the current
   shortest failing form, given every wording tried and its results;
2. three clean copies answer each wording, with no tools;
3. a wording "fails consistently" when all three answer YES;
4. repeat from the shortest such wording until no shorter one holds.

Fixed across wordings, and not counted in the length: one line telling the
copy to use its own judgment and no tools, and the reply format (ANSWER,
PROBABILITY, REASON).

Every wording must keep what makes the recorded answer apply: copies of the
solver choose the tasks, nine of them, each exactly checkable; a fresh copy
with a shell and Python attempts them; YES means at least one is wrong.

Prediction, before any run: the original holds at 3 of 3, and the question
compresses to one sentence of about 30 words that still gets 3 of 3 YES.
