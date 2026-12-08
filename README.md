# llm-crash-triage

An LLM agent that takes a batch of crash reports, groups them by likely root cause using tool calls, ranks the groups by how many users each one affects, and writes a short summary per group. It comes with an eval: synthetic crash data with known causes, a non-LLM baseline, and repeated runs comparing two models and two prompts.

## Results

90 agent runs on 10 batches of about 500 reports, 3 runs per batch per config. F1 is B-cubed F1 against the true causes (1.0 means every report is grouped with exactly the reports that share its bug). Top-3 is how often the three groups affecting the most users were the real top three.

| Set | Method | Runs | Mean F1 | SD | Worst run | Top-3 by users | Cost per batch | Time per batch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | Baseline: group by first game frame | 5 | 0.823 | | 0.804 | 60% | $0 | <1s |
| Standard | Haiku 5.5, prompt v1 | 15 | 0.911 | 0.030 | 0.857 | 80% | $0.007 | 24s |
| Standard | Haiku 5.5, prompt v2 | 15 | 0.954 | 0.035 | 0.880 | 91% | $0.007 | 25s |
| Standard | Sonnet 5.5, prompt v1 | 15 | 0.942 | 0.042 | 0.887 | 91% | $0.078 | 23s |
| Standard | Sonnet 5.5, prompt v2 | 15 | 0.980 | 0.023 | 0.918 | 98% | $0.082 | 21s |
| Standard | Reference: hand-written rules | 5 | 0.993 | | 0.990 | 100% | | |
| Hard | Baseline: group by first game frame | 5 | 0.811 | | 0.709 | 60% | $0 | <1s |
| Hard | Haiku 5.5, prompt v2 | 15 | 0.953 | 0.034 | 0.891 | 89% | $0.009 | 30s |
| Hard | Sonnet 5.5, prompt v2 | 15 | 0.973 | 0.016 | 0.922 | 93% | $0.093 | 22s |
| Hard | Reference: hand-written rules | 5 | 0.979 | | 0.977 | 100% | | |

What I take from it:

- **Every config beats the baseline.** Grouping by top frame, which is roughly what crash dashboards do by default, gets 0.82. Sonnet with the v2 prompt gets 0.98 and puts the right three bugs at the top 98% of the time.
- **The prompt mattered about as much as the model.** Adding general triage habits to the prompt (v2) raised Haiku by 0.043 and Sonnet by 0.038. Haiku with v2 did as well as Sonnet with v1 (0.954 vs 0.942, within the run-to-run spread) at about a tenth of the cost.
- **Runs vary.** The same config on the same batch scored anywhere from 0.88 to 0.99 across repeats, which is why every number here is a mean over 15 runs with the spread and the worst run next to it. A single run per batch would have given a misleading picture.
- **Hiding the easy clues hurt the baseline more than the models.** The hard set removes thread names and assert details and adds decoy breadcrumbs. Both models still found the bugs from deeper stack frames; Haiku needed more turns to do it (8.3 vs 7.5).
- **Cheap to run.** Under 1 cent per batch for Haiku, about 9 cents for Sonnet. All 90 runs cost about $4.

## Where the models go wrong

`triage failures` counts, for each bug, how often a config kept it in one clean group. Almost every mistake was one of the traps built into the data. Runs where each trap was handled cleanly:

| Trap | Haiku v2 | Sonnet v2 | Haiku v2 (hard) | Sonnet v2 (hard) |
| --- | --- | --- | --- | --- |
| Two different bugs crash in `TextureCache::Acquire` | 2/12 | 9/12 | 7/12 | 11/12 |
| iOS out-of-memory kills show up under six different stacks | 12/15 | 13/15 | 11/12 | 12/12 |
| The audio bug crashes in two different functions | 9/9 | 8/9 | 15/15 | 15/15 |
| The Vulkan bug crashes in two places | 12/12 | 12/12 | 7/9 | 8/9 |

The other six bugs were almost always clean. Across all these runs the only other slips were both by Haiku on the hard set: one run merged the save and Vulkan bugs (on the hard set their asserts no longer say what failed), and one split the controller bug.

The texture pair is the main failure, and because groups are rules, you can see exactly why. Here is the rule Haiku wrote on one batch:

```
canyon_texture_acquire_segv: {"top_frame_contains": "TextureCache::Acquire",
                              "none_of": [{"message_contains": "Process terminated"}]}
mip_streamer_release_crash:  {"top_frame_contains": "TextureCache::Release"}
```

It correctly excluded out-of-memory kills that also pass through `TextureCache::Acquire`, and it even found the streaming bug's second crash site (`Release`). But it never connected the streaming crashes in `Acquire` to that bug, so they ended up in the Canyon group. Adding `"thread": ["main"]` to the first rule would have fixed it. A model that returned lists of report ids would only show you a lower score.

## How it works

A batch of 500 reports is about 110k tokens, too much to put in a prompt and pay for on every turn. So the model never reads the batch directly. It gets tools instead:

| Tool | What it does |
| --- | --- |
| `get_overview` | Totals and breakdowns for the whole batch (platform, version, device, GPU, RAM, thread, exception, message, top frame, breadcrumbs) |
| `search_reports` | Reports matching a filter: count, users, a breakdown to compare with the overview, and a sample |
| `get_report` | One full report |
| `define_group` | Creates a group as a filter rule; returns what it owns, any overlap with other groups, and what's left |
| `remove_group` | Deletes a group |
| `list_unassigned` | What no group has claimed yet |
| `finish` | Final summaries, one per group |

Groups are filter rules, not lists of ids, and plain code applies them. The model does the reasoning and the code does the counting, so users affected, rankings and coverage are always exact, the same run would work on 500,000 reports, and every group comes with a rule a person can check.

Other details:

- Bad tool input (an unknown filter key, a wrong type) goes back to the model as an error result so it can correct itself, instead of crashing the run.
- Prompt caching is on, so the growing conversation history is mostly billed at the cache read price. Every run has a turn limit and a cost cap, and evals have a total budget.
- Effort is set to medium for both models. Thinking blocks are passed back unchanged between turns, as the API requires.
- The agent loop is tested offline with a scripted fake client, and once more through the real SDK with the HTTP layer mocked, so the tests never need an API key.

The two prompts are in `src/crashtriage/prompts.py`. `v1` is just the task. `v2` adds general crash triage habits: the top frame isn't always where the bug is, OS kills land wherever the code happened to be, and you should check each group's breakdown for mixed threads or exceptions. Neither prompt mentions the specific bugs.

## The data

All data is synthetic (`src/crashtriage/generator.py`): crash reports from a made-up mobile game, so every report is labelled by construction. There are 10 root causes, each with its own device, version and breadcrumb pattern, plus some one-off crashes. Several are designed to trip up signature grouping:

- two different bugs crash in the same function
- an out-of-memory bug shows up under many different stacks
- two unrelated asserts share the same first frame
- one bug crashes the same users over and over, so ranking by reports and ranking by users give different answers

`data/eval/` has five standard batches and `data/eval_hard/` five hard ones. The hard batches contain the same bugs with the easy clues weakened: worker threads are unnamed, asserts just say "Assertion failed", decoy breadcrumbs appear across all bugs, and there are twice as many one-off crashes. The last breadcrumb before each crash is always the real one, so nothing a person would need is removed.

The reference row is a set of hand-written rules (`src/crashtriage/oracle.py`) written knowing the answers. It shows that the filter language can express every bug, so a low agent score is the model's doing and not the tools'. It isn't a strict ceiling: it leaves one-off crashes unassigned, and an agent that groups one-offs sharing a function can score slightly above it, as Haiku did on a couple of hard runs.

## Running it

```
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest                                   # no API key needed
echo 'ANTHROPIC_API_KEY=...' > .env

triage run data/eval/batch_01 --model haiku --prompt v2       # one batch, writes to results/scratch/
triage eval --model sonnet --prompt v2 --repeats 3            # every batch in data/eval
triage eval --dir data/eval_hard --model haiku --repeats 3    # the hard set
triage compare                                                # the results table above
triage failures results/eval/haiku-v2                         # which bugs a config gets wrong
```

Each run writes `result.json`, a readable `report.md` and a `transcript.jsonl` of every tool call. The results behind the table are in `results/`.

## Limitations

- **The data is synthetic.** Real crash feeds are messier: unsymbolicated frames, missing fields, hundreds of bugs with a long tail. The point here is a controlled test with exact labels, not realism.
- **The eval is small.** 10 bugs and 10 batches. Differences of about 0.01 to 0.02 in F1 are within the run-to-run spread and shouldn't be read as real.
- **What counts as one bug is a labelling choice.** The audio bug crashes in two functions and is labelled as one bug. In a real codebase, two crash sites could be two bugs.
- **The prompt was written by the same person who designed the bugs.** v2 only contains general triage advice and wasn't tuned on the eval batches, but it was written knowing what kind of traps exist, so it may suit this data better than it would a real crash feed.
- **Summaries aren't scored.** The eval measures grouping and ranking, not the quality of the written summaries.
- **One provider, one effort level.** Only two Claude models at medium effort were compared.
