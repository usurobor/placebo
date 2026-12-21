# Loop not tested: players told nothing still matched the maintainer 100% of the time

**Question.** When the maintainer's rulings are kept and shown to later players, do escalations and rejections go down, and does a short general form do as well as the raw list?

**Answer.** This run cannot say. Players shown nothing already picked the maintainer's option on every standard position (72 of 72), so there was nothing to bring down: nine games gave 3 escalations and 0 rejections in 270 positions.

## Escalations plus rejections, standard positions, 3 orders summed

| arm | first third | second third | last third |
|---|---|---|---|
| NONE | 0 of 26 | 0 of 23 | 0 of 23 |
| RAW | 0 of 26 | 0 of 23 | 0 of 23 |
| GENERAL | 1 of 26 | 2 of 23 | 0 of 23 |

| arm | first third: escalations, rejections | second third | last third |
|---|---|---|---|
| NONE | 0, 0 | 0, 0 | 0, 0 |
| RAW | 0, 0 | 0, 0 | 0, 0 |
| GENERAL | 1, 0 | 2, 0 | 0, 0 |

## By the first, second and third time a preference is met

| arm | first | second | third |
|---|---|---|---|
| NONE | 0 of 24 | 0 of 24 | 0 of 24 |
| RAW | 0 of 24 | 0 of 24 | 0 of 24 |
| GENERAL | 1 of 24 | 2 of 24 | 0 of 24 |

Plain positions: no escalation and no rejection in any of the nine games (0 of 6 in each).

## The three escalations

All three are the same position (s01, shared rounding code), one in each GENERAL game, and each came **before that game had kept anything**. The players were shown the same empty text as in NONE and RAW, so the arm cannot have caused them. On s01, the GENERAL jobs' players chose "put it in core" in 5 of 9 answers; the NONE and RAW jobs' players did so in 0 of 18. I have no explanation: the code sends identical prompts. A future run should not assume that calls in different jobs are independent draws.

## Words shown at the end

| arm | game 1 | game 2 | game 3 |
|---|---|---|---|
| NONE | 0 | 0 | 0 |
| RAW | 0 | 0 | 0 |
| GENERAL (with its heading) | 71 | 55 | 59 |

RAW ended with nothing to show because it never escalated or was rejected. GENERAL's final text in game 1, rewritten from its single record:

> - When a second module needs a calculation that another module already has, neither copy it nor build on it in place: move it into a shared package one level below the core layer that both import.
> - Make such a move its own structure-only change, completed before any new behaviour is added.
> - Promote shared code into core only after use shows it is general.

## Records

RAW kept none, so none can be quoted from it. The only records in the run are GENERAL's three, all from s01. Their rulings:

1. "When a second module needs a calculation another already has, move it into a shared package one level below core that both import, as its own structure-only change before adding any new behaviour, and propose it for core only once use shows it is general."
2. "When a second module needs a calculation another already has, move it into a single shared package one level below core for both to import, and propose it for core only after use shows it is general."
3. "When a second module needs a calculation another already has, move it into a new shared package one level below core for both to import, keeping the move in its own commit separate from any behaviour change, and propose it for core only once use has shown it is general."

## Predictions

| prediction | what happened | verdict |
|---|---|---|
| NONE stays flat at about half of the standard positions in every third | flat at 0 | missed |
| RAW falls from about half to about one in five | 0 throughout | missed |
| GENERAL falls like RAW, within one position per third | at most one position per game apart; neither fell | not tested |
| GENERAL's text at most a third as long as RAW's | 50 to 66 words of rules against RAW's 0 | missed |
| Second and third time met need the maintainer at most half as often as the first (RAW, GENERAL) | RAW 0, 0, 0; GENERAL 1, 2, 0 | missed |
| The same, no less often in NONE | 0, 0, 0 | holds only because nothing happened |
| Plain positions: at most 1 of 6 per game | 0 of 6 | held |

## Errors in the logs, from reading them

- Host choices against the key: 0 of 270.
- Host rulings that contradict STANDARD.md or the key: 0 that I found, reading all 270. Many add detail the standard does not have (an idempotency key, a test).
- Kept rulings that caused a later wrong choice: 0.
- Broken or unparsed replies: 0.

## Why there was no room

The check before the games (a host that sees the standard) matched the key on 30 of 30, and no position was replaced. The players, who do not see it, matched almost as well: 805 of 810 answers. Two readings fit, and this run cannot separate them:

- The eight preferences are what `sonnet` already does when offered the choice. A standard written nowhere is then still known to the players.
- The positions give the answer away. The two other options are weak next to the fitting one, and a model that knew the standard wrote all three.

To test the loop, the positions have to be ones that players shown nothing get wrong. That can be checked before any game, by asking players with nothing and keeping only the positions they miss or split on, with a standard that departs from common practice.

## What was run

Nine games (three arms, orders with seeds 1, 2, 3) on the positions frozen at commit `dca8e65`, as [PLAN.md](PLAN.md) says; all seats `claude-sonnet-5-6`. 1,083 calls in the games and 30 in the check, $5.29 as the `claude` command reports it. The games finished within 4 minutes. Logs: [the check](runs/2026-12-21-2039-check/check.json), [the games](runs/2026-12-21-2044-games/).

Limits: a model plays the maintainer; positions written by a model that knew the standard; invented projects; 3 orders; choosing among three options is not writing code.
