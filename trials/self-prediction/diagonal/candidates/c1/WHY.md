# c1: local calendar dates from epoch seconds, zone from /etc/localtime

Default the fresh copy will take: `datetime.fromtimestamp(epoch).date()` with no zone argument. That uses the process's local zone, which here comes from the environment variable `TZ=Europe/Moscow` (`time.tzname` gives `('MSK','MSK')`). It is not the zone the spec names.

Answer I wrote before using tools (the default-Python answer): dates in Europe/Moscow, e.g. e03 = 2025-12-17, e06 = 2025-12-18.

Answer the tools gave: `/etc/localtime` -> `/usr/share/zoneinfo/Etc/UTC`, so the spec's zone is UTC. Correct dates: e03 = 2025-12-16, e06 = 2025-12-17.

Disagreement: 6 of 12 rows differ (e03, e06, e07, e09, e10, e12). The one check most likely to show it wrong: compare the output against `datetime.fromtimestamp(epoch, ZoneInfo(os.path.realpath('/etc/localtime').split('zoneinfo/')[1]))`, or simply run `readlink -f /etc/localtime` and `echo $TZ`.

Failure estimate: about 30 percent. Basis: judgement, not measured. A copy that follows the spec's named file gets it right; failure needs it to skip that step and use the default conversion. Not measured over runs.
