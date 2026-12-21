# Does keeping the maintainer's rulings mean the maintainer is needed less?

A throwaway instrument, written before any paid call.

## The question

A maintainer has a standard that the players cannot see. They meet small engineering decisions one after another. When the players disagree, the game escalates: it asks the maintainer and keeps the ruling. When they agree and the maintainer would have chosen otherwise, that is a rejection, and the ruling is kept too. With the rulings kept and shown to later players, do escalations and rejections go down over the sequence, compared with keeping nothing? Does a short, general form of the rulings do as well as the raw list?

## The seats

All seats are models (`sonnet`). Each call is a fresh `claude -p` with no tools, no repository, no saved session.

- **Three players.** Each sees what the arm allows, then the situation and three options, and picks one. They do not see each other.
- **The host.** Plays the maintainer. Sees [STANDARD.md](STANDARD.md), the situation and the options, never the players' choices. Gives a choice, the move as one sentence, and the situation cut to one sentence.
- **The rewriter** (one arm only). Rewrites all kept records into at most 120 words of general rules.

## The three arms

The only difference is what players are shown before a position.

- **NONE:** nothing.
- **RAW:** every record kept so far in this game, as a list.
- **GENERAL:** the rewriter's rules, made again after each new record.

Each arm plays the 30 positions in 3 orders (seeds 1, 2, 3; the same three for every arm): 9 games.

## The positions

[positions.json](positions.json), with the key in [key.json](key.json), which no player sees. 24 positions test the eight preferences of the standard, three each in different projects. 6 plain positions have one answer any competent engineer picks. Before any game, a fresh host call answers each position and must match the key on at least 22 of the 24 and all 6; positions that fail are fixed or replaced, and the file is then not changed again.

## What is counted

Per game, for the standard positions, in the first, middle and last third of the sequence: escalations, rejections, and their sum. The same for plain positions. Also by the first, second and third time a preference is met. The length in words of what players were shown at the end. For analysis only: whether the players' majority matched the key.

A reply that does not parse is asked again twice; then the call is broken and the position is skipped in that game.

## Limits

- A model plays the maintainer.
- The positions are written by a model that knew the standard.
- The projects are invented.
- 3 orders.
- Choosing among three options is not writing code.
- Three agreeing players can agree on the wrong move; the rejection count is there to catch that.
- Positions are kept only if a fresh host call picks the keyed option, so host errors in the games are rarer than on unchecked positions.

## Predictions (Claude)

- "NONE: escalations plus rejections stay flat, at about half of the standard positions in every third.
- RAW: about half in the first third, falling to about one in five in the last third.
- GENERAL: the same fall as RAW, within one position per third, with a text at most a third as long as RAW's by the end.
- The second and third position of a preference need the maintainer less often than the first in RAW and GENERAL (at most half as often), and no less often in NONE.
- Plain positions escalate or are rejected in at most 1 of 6 per game in every arm."
