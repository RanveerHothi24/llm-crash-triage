# llm-crash-triage

An LLM agent that takes a batch of crash reports, groups them by likely root cause using tool calls, ranks the groups by how many users each one affects, and writes a short summary per group.

Work in progress: the agent works, the full model comparison is next.

## How it works

A batch of 500 reports is about 110k tokens, too much to paste into a prompt and too much to pay for on every turn. So the model never reads the batch directly. It gets tools instead:

| Tool | What it does |
| --- | --- |
| `get_overview` | Totals and breakdowns for the whole batch (platform, version, device, GPU, RAM, thread, exception, message, top frame, breadcrumbs) |
| `search_reports` | Reports matching a filter: count, users, a breakdown to compare with the overview, and a sample |
| `get_report` | One full report |
| `define_group` | Creates a group as a filter rule; returns what it owns, overlaps with other groups, and what's left |
| `remove_group` | Deletes a group |
| `list_unassigned` | What no group has claimed yet |
| `finish` | Final summaries, one per group |

Groups are filter rules, not lists of ids, and plain code applies them. The model does the reasoning and the code does the counting, so users affected, rankings and coverage are always exact, the run works the same on 500 reports or 500,000, and every group comes with a readable rule you can check.

Bad tool input (an unknown filter key, a wrong type) goes back to the model as an error result so it can fix it, rather than crashing the run. Each run has a turn limit and a cost cap. Prompt caching is on, so the growing conversation history is mostly billed at the cache read price.

Two system prompts are compared: `v1` is just the task, `v2` adds general crash triage habits (the top frame isn't always where the bug is, OS kills land anywhere, check each group's breakdown for mixed threads or exceptions). Neither mentions the specific bugs in the data.

## Running it

```
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest                                   # no API key needed, the agent tests use a fake client
echo 'ANTHROPIC_API_KEY=...' > .env

triage run data/eval/batch_01 --model haiku --prompt v2
triage eval --model sonnet --prompt v2   # all 5 batches, stops starting new ones past --budget
triage compare                           # results table
```

Each run writes `result.json`, a readable `report.md` and a `transcript.jsonl` of every tool call to `results/<model>-<prompt>/<batch>/`.

## Data

All data is synthetic (`src/crashtriage/generator.py`): crash reports from a made-up mobile game, so every report's real cause is known. There are 10 root causes, each with its own device, version and breadcrumb pattern, plus a few one-off crashes. Several are designed to trip up signature grouping: two different bugs crash in the same function, an iOS out-of-memory bug shows up under many different stacks, and two unrelated asserts share the same first frame. One bug crashes the same users over and over, so ranking by reports and ranking by users give different answers.

`data/eval/` holds five fixed batches of 500 reports (seeds 11 to 55), each with 6 to 10 causes in different proportions.

## Scoring

B-cubed F1 over reports, plus whether the top 3 groups by users affected match the real top 3. Reports left unassigned count as groups of one.

As a check that the tools can express every cause, a hand-written set of rules (`ORACLE` in `tests/test_tools.py`) scores 0.99 on every batch. The missing 1% is one-off crashes left unassigned on purpose.

| Method | Mean B-cubed F1 (5 batches) |
| --- | --- |
| Baseline: group by first game frame | 0.823 |
| Hand-written rules (ceiling) | 0.993 |
