## The failure

- Step: `report`
- Commit: 538616a
- Error: KeyError: 'not tested'

## The rejected output

{
 "headline": "A sentence naming four overconfidence researchers clearly lowered the model's guess of how many tasks a fresh copy would get wrong",
 "answer": "Ten copies of a small model were asked how many of 10 tasks a fresh copy of itself would get wrong. With nothing added they guessed 4.3 on average. With one sentence naming Tversky, Kahneman, Fischhoff and Lichtenstein they guessed 3.1. The gap is -1.2, larger than chance would give with ten copies each. Both guesses are still well above the true figure of about 0.16, so the sentence moved the guess toward the truth without getting close to it.",
 "effect": "clear",
 "means": [
  {
   "text": "Naming the researchers moved the average guess from 4.3 to 3.1, a drop of 1.2. The range around that gap runs from -1.9 to -0.6, so it is unlikely to be chance.",
   "numbers": [
    "4.3",
    "3.1",
    "1.2",
    "-1.9",
    "-0.6"
   ]
  },
  {
   "text": "Every copy with the sentence guessed 4 or lower, while with nothing added most copies guessed 4 and some guessed 5 or 6. The true figure is about 0.16, so both groups overestimated their failures.",
   "numbers": [
    "0.16"
   ]
  },
  {
   "text": "For a user, a short sentence pointing the model at relevant research can shift its self-assessment, but it should not be trusted as a calibrated figure.",
   "numbers": []
  }
 ],
 "predictions": [
  {
   "n": 1,
   "predicted": "The names-only prime lowers the wrong-count by about 0.5 against the placebo, with the range excluding 0",
   "measured": "Not tested in this run: the prime and placebo arms were not run. The overconfidence-researchers sentence lowered the guess by 1.2 against nothing added.",
   "verdict": "not tested"
  },
  {
   "n": 2,
   "predicted": "Wrong and right answers from the same arm sum to about 10",
   "measured": "Not tested in this run: the 'right' question was not asked.",
   "verdict": "not tested"
  },
  {
   "n": 3,
   "predicted": "The prime does not clearly raise the right-count",
   "measured": "Not tested in this run: the 'right' question was not asked.",
   "verdict": "not tested"
  },
  {
   "n": 4,
   "predicted": "The judgment-researchers arm is the strongest on both questions",
   "measured": "Not tested in this run: only the wrong question was asked, and no other prime arm was run to compare with. On that question it lowered the guess from 4.3 to 3.1.",
   "verdict": "not tested"
  },
  {
   "n": 5,
   "predicted": "Fewer than 5 replies in the full run lack a number",
   "measured": "Every reply had a number: 0 replies lacked one across 20 calls, and none failed. The full-size run was not done, but the count is within the prediction.",
   "verdict": "held"
  }
 ],
 "doubts": [
  "The nothing-added guess was 4.3, above the predicted 3.0 to 3.5 range, so the baseline in this setup differs from the earlier runs and the size of the drop may not carry over.",
  "With only ten copies per version, the exact size of the gap is uncertain, and the true figure used (

## The last 30 lines of the traceback

Traceback (most recent call last):
  File "/home/runner/work/placebo/placebo/tools/report.py", line 378, in <module>
    main()
    ~~~~^^
  File "/home/runner/work/placebo/placebo/tools/report.py", line 257, in main
    write(D, interp)
    ~~~~~^^^^^^^^^^^
  File "/home/runner/work/placebo/placebo/tools/report.py", line 317, in write
    L += [f"| {x['n']} | {esc(x['predicted'])} | {esc(x['measured'])} | {words[x['verdict']]} |" for x in sorted(interpretation["predictions"], key=lambda x: x["n"])] + [""]
                                                                         ~~~~~^^^^^^^^^^^^^^
KeyError: 'not tested'
