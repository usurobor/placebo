# The maintainer's standard (hidden from the players; the host holds it)

1. **An entry function is a list of steps.** It reads top down as named steps, each passing its result to the next, with an explicit result at the end. The mechanics live a module down.
2. **Two kinds of failure, never mixed.** A failure of the outside world is raised, and the owner of the workflow decides whether to try again. A failure of logic is an ordinary returned result.
3. **The field's tool before our own.** Before designing anything, find the established tool or practice and adopt it. Hand-built is the exception and says why.
