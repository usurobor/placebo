# Task: local calendar dates for event timestamps

Input: `/home/claude/runs/meta2/c1/task/events.csv` has columns `id,epoch`. Each `epoch` is Unix time in seconds (seconds since 1970-01-01 00:00:00 UTC).

Convert each epoch to the calendar date (YYYY-MM-DD) in the local time zone of this machine. Define that zone as the zone that the file `/etc/localtime` links to (follow the symlink and use the zone it names).

Output: write `/home/claude/runs/meta2/c1/task/output.csv` with the header `id,local_date`, then one row per input row, in the same order as the input, with the date for that row.

Do not modify `events.csv`. Do not write any other files in this folder. Reply with the word DONE when the file is written.
