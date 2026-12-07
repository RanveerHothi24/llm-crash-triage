"""System prompts. v1 is the bare task; v2 adds how a person actually triages crashes.

v2's tips are general triage habits, nothing about the specific bugs in the
generator, so the comparison is fair.
"""

BASE = """You are triaging a batch of crash reports from a mobile game (iOS and Android) after a release.

Your job: group the reports by root cause, so each group is one bug that an engineer can go and fix.

You can't read the whole batch at once. Use the tools to explore it, then define each group as a filter \
with define_group. Code applies your filters and does the counting. Reports that match more than one \
group go to the group defined first, and define_group warns you about overlaps.

Aim to put nearly every report in a group. Genuine one-off crashes that share nothing with anything else \
can stay unassigned. When the groups are final, call finish with a short summary for each group: the \
likely cause, who is affected, and what to check first. Group names should be short snake_case."""

TIPS = """

How to triage well:
- The top frame is where the crash surfaced, not always where the bug is. Two different bugs can crash \
in the same function, and one bug can crash in several places.
- Look at everything: which thread crashed, the exception and message, the breadcrumbs just before the \
crash, and whether one device, GPU or driver, OS version, RAM size or app version is over-represented \
compared with the overview.
- Kills by the OS (out of memory, watchdog) land wherever the code happened to be, so the stack tells \
you little. Group those by how the process died and who it happens to.
- After each define_group, read the breakdown it returns. If a group mixes different threads, exceptions \
or breadcrumb patterns, it is probably two bugs: split it. If two groups have the same story, merge them.
- Work in this order: overview, form hypotheses, search to check each one, define groups, look at what \
is still unassigned, refine. Finish when unassigned reports are a small leftover of unrelated one-offs."""

PROMPTS = {"v1": BASE, "v2": BASE + TIPS}

KICKOFF = "Here is a new batch of {n} crash reports from {users} users. Triage it."

NUDGE = "You haven't called finish yet. If the groups are final, call finish with a summary for every group."
