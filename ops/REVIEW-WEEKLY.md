# Weekly review

Judge direction. The daily review judges commits.

## Steps by kind

| Step | Kind | Why a model |
|---|---|---|
| Yield per feed, counts per week, check results | script | |
| Judge coverage, yield, quality and next step | model | Weighing evidence about direction |
| Review the loops and the feed list | model | Deciding what to add, remove or mechanize |
| Search for existing projects that could replace our code | model | Judging fit from documentation |
| Look for sources the feeds miss | model | Open-ended search |

## Steps

1. Read the week's daily reviews, `cases/README.md`, `sources/SOURCES.md`, `cases/CANDIDATES.md`, `QUEUE.md` and the root `README.md`.
2. Answer, with evidence from the repository:
   - **Coverage.** Which kinds of work do the cases cover, and which are missing?
   - **Yield.** What did this week's cases add to the protocol that earlier cases had not? A week that added nothing is a signal to slow the harvest.
   - **Quality.** How many errors of substance did the checkers find in drafts, and did the daily spot checks find any after commit?
   - **Queue.** Which items have waited more than three days? Rewrite each one smaller, or act on its default and say so.
   - **Next step.** Is the casebook ready for the next stage in the README's status section (protocol, then a first trial)? Name what is missing.
3. Review the loops themselves. A loop is any job in `ops/README.md`, or any step a job repeats.
   - **Feeds.** Run `python3 ops/pull.py yield`. For each feed in `sources/feeds.tsv`: retain it if it produced a take or watch in the last four weeks, tighten its query if it pulls mostly skips, and remove it after four weeks with none. Add a feed when a taken study came from outside every feed, or when a kind of work has no feed. Use web search here, once a week, to look for sources the feeds miss.
   - **Add.** Which recurring manual step or recurring failure this week has no loop?
   - **Remove.** Which loop produced nothing the maintainer or another loop used?
   - **Keep.** Which loops earned their cost, and on what evidence?
   - **Mechanize.** For each step where a language model ran, ask whether a script could do it: fetching, hashing, format checks, recomputing rates from counts, comparing a case's numbers with released data. Move one such step into `ops/check.py` or a workflow each week, and record the tokens it saves.
   - **Simplify.** Open `ops/log/build-or-borrow.md`. Take the next `unchecked` item, or the decision with the oldest date. Write its requirements if missing, open the closest one or two existing projects, and apply the six gates with evidence. If all pass, replace our code with the project in one commit and delete what it replaces. Record the lessons either way, and act on one queued lesson. Ask the same of the project as a whole once a month.
   - **Skills.** Read `skills/README.md`. Name the untested skill with the most exposure, and say what its trial needs that is still missing.
   - **Cost.** Report the week's model usage per loop where it is known, and the cost per accepted case.
4. Name one thing to stop doing if the evidence supports it.
5. Write `reviews/week-YYYY-MM-DD.md`, one screen long, ending with **For you**.
6. Commit and push. End the session with the same text as the final message.
