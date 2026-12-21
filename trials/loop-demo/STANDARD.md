# The maintainer's standard (hidden from the players; the host holds it)

Eight preferences, taken from what the maintainer of this project ruled during one week of review.

1. **One home for shared code.** Code that two units need is never written twice. It gets a provisional shared home one level below the guarded layer, and is proposed for the guarded layer only after use shows it is general.
2. **An entry function is a list of steps.** It reads top down as named steps, each passing its result to the next, with an explicit result at the end. The mechanics live a module down.
3. **A name is for the cold reader.** Someone who sees only the call must be able to say what it gives. Name a thing for what it gives, not for how it works.
4. **A rule that matters is held by a check.** Telling the writer does not count. When a mistake comes back, a check is added in the same change that fixes it.
5. **Two kinds of failure, never mixed.** A failure of the outside world is raised, and the owner of the workflow decides whether to try again. A failure of logic is an ordinary returned result.
6. **The field's tool before our own.** Before designing anything, find the established tool or practice and adopt it. Hand-built is the exception and says why.
7. **One small change at a time.** A change of structure and a change of behaviour go in separate commits. New behaviour starts with a test that fails.
8. **Nothing is exposed without a need.** A new public name has a user today and a stated reason. Nothing is built for a use that does not exist yet.
