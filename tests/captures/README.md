# Captured output of the `claude` command

What the command `claude -p ... --output-format json` really printed in nine cases: standard output, standard error and exit code of each (`NAME.stdout`, `NAME.stderr`, `NAME.exit`). The tests of `infra/claude.py` read them as the truth about what the command prints.

- Command version: 2.1.353 (Claude Code), in `version.txt`.
- Captured on 20 December 2026 by a one-off workflow on the branch `test/capture-cli-2026-12-20`.
- Cases: `answered`, `answered-system`, `bad-model`, `max-turns`, `timeout`, `bad-flag`, `no-token`, `bad-token`, `empty-prompt`.
- No secrets: the bad-token case used the made-up value `not-a-real-token`, and the files hold no token.
