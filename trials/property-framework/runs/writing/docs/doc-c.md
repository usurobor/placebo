1: Runbook: Restart the nightly backup job
2: Use this runbook when the nightly backup job fails or stalls.
3: The job copies the orders database to cloud storage at 2 a.m.
4: You need the operator role to run the steps below.
5: Open the operations console and sign in with your work account.
6: Select the Backups tab.
7: Find the nightly backup job in the list.
8: Check the status column first.
9: A green status means the job finished.
10: An amber status means the job still runs.
11: A red status means the job failed.
12: Wait 30 minutes if the status is amber.
13: Open the log if the status is red.
14: The log shows the last error in the top line.
15: If the error says "disk full," free space on the backup volume.
16: Delete backups older than 30 days to free space.
17: Absolutely never delete a backup from the last 30 days.
18: If the error says "timeout," check the network link to cloud storage.
19: Run the link test from the Tools menu.
20: Escalate to the network team if the link test fails twice.
21: If the error says "locked," look for a long query on the orders database.
22: Ask the database owner to stop the query.
23: Restart the backup job after you fix the cause.
24: Select the job and click Restart.
25: Watch the progress bar for five minutes.
26: The progress bar should move at least one percent per minute.
27: Stop the job if the bar does not move.
28: Wait ten minutes, then start the backup task again.
29: A full run takes about three hours.
30: The job writes a checksum file when it finishes.
31: Make a comparison of the checksum with the value in the log.
32: Mark the job as verified if the values match.
33: Open an incident if the values differ.
34: Record each restart in the shift notes.
35: Include the time, the error, and the fix.
36: Tell the on-call manager if the job misses two nights in a row.
37: The on-call manager decides whether to pause the release.
38: Keep the last seven daily backups on the volume.
39: Keep the last four weekly backups in cloud storage.
40: Test and verify a restore from a weekly backup on the first Monday of each month.
41: Add the result of each restore test to the shift notes.
42: Review this runbook every six months.
