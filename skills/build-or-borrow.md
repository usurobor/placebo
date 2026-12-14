# Deciding to build or borrow

<!-- Generated from build-or-borrow.json by ops/render_skills.py. Edit the JSON. -->

A build-or-borrow decision says whether an existing project replaces code we would write, with evidence a reader can check and lessons we keep either way.

### 1. Every claim about something outside this text carries a locator a reader can follow in under a minute

Shared property: [located-claim](properties/located-claim.json).

**Why.** A claim with a locator costs a minute to check. A claim without one costs a search, so nobody checks it, and an unchecked claim is an opinion.

**Verify.**

- By script: Each claim is an instance of an evidence type in properties/library.cue, and properties/verify.py resolves it: code by repository, commit, file and lines; a PDF by file hash, page and quote; our own run by commit and path.
- By reader: For each resolved instance, read the text the script printed and judge whether it supports the claim.

- ❌ It requires an OpenAI key.
- ✅ It raises an error without OAI_KEY (main.py, lines 190-193, at commit 5fbf245).

### 2. Requirements are written before any project is opened

**Why.** Requirements written after looking bend toward what was found, or toward what is already built.

**Verify.**

- By script: The commit that adds the requirements is older than the commit that adds the first candidate.

- ❌ Requirements, written 14 Dec 2026 (after the code).
- ✅ Requirements R1 to R4, committed before the search.

### 3. A gate nobody checked is recorded as unknown

**Why.** An assumed pass adopts a dead or unfit project. An assumed fail rebuilds something that existed.

**Verify.**

- By script: Every gate row has a result of pass, fail, unknown or not run, and every pass or fail has a locator.

- ❌ G5 Alive and licensed: pass. Apache-2.0.
- ✅ G5: fail. Apache-2.0 (LICENSE); the latest commit is dated 26 Mar 2024 (commit 5fbf245), more than 12 months ago.

### 4. Every project opened yields lessons, adopted or not

**Why.** A rejected project still shows what its authors learned by running it. Recording only the verdict throws that away.

**Verify.**

- By reader: Each candidate has a lessons table, and each lesson is adopted with a commit, queued, or declined with the condition that reopens it.

- ❌ Verdict: build.
- ✅ Verdict: build. Lesson adopted: pull.py reports a saturated feed (commit baed9cf).
