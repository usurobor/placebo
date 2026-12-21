# The codex adapter

A second wrapper of a command-line model tool: one run of the `codex` command, and a receipt of what it did, in `infra/codex.py`.

A call takes a prompt, a model name, a working folder (none means a fresh empty one) and a deadline in seconds, 600 unless given. It runs `codex exec --json --model <model> <prompt>` once, with no input, and says what happened. Nothing the process does is raised.

The command prints one JSON object with `message` (text), `failed` (true when it ran and reports an error) and `error` (text). The account is one of five outcomes: answered, with the message; the command reported an error, with its text; the deadline passed, with the seconds; the process failed, with its exit code and the first 300 characters of what it said; or its output was not that JSON, with what was seen.

At the deadline the process and everything it started is killed. The receipt keeps the request, the command, the exit code (none when it never started or was killed), both outputs, the start time and the seconds.
