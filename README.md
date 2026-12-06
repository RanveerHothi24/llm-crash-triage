# llm-crash-triage

An LLM agent that takes a batch of crash reports, groups them by likely root cause using tool calls, ranks the groups by how many users each one affects, and writes a short summary per group.

Work in progress. Right now it has the synthetic data, a non-LLM baseline and the scorer. The agent and the model comparison come next.

## Running it

```
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
triage eval-baseline            # baseline on the 5 eval batches
triage generate --seed 1 --out data/scratch
triage baseline data/scratch/reports.jsonl --out results/scratch.json
triage score results/scratch.json data/scratch -v
```

## Data

All data is synthetic (`src/crashtriage/generator.py`): crash reports from a made-up mobile game, so every report's real cause is known. There are 10 root causes, each with its own device, version and breadcrumb pattern, plus a few one-off crashes. Several are designed to trip up signature grouping: two different bugs crash in the same function, an iOS out-of-memory bug shows up under many different stacks, and two unrelated asserts share the same first frame.

`data/eval/` holds five fixed batches of 500 reports (seeds 11 to 55), each with 6 to 10 causes in different proportions.

## Scoring

B-cubed F1 over reports, plus whether the top 3 groups by users affected match the real top 3. Reports left unassigned count as groups of one.

| Method | Mean B-cubed F1 (5 batches) |
| --- | --- |
| Baseline: group by first game frame | 0.823 |
