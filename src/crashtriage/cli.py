from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

from . import baseline, generator, scoring
from .models import TriageResult, read_json, read_reports, write_json, write_reports

EVAL_SEEDS = [11, 22, 33, 44, 55]


def cmd_generate(args: argparse.Namespace) -> None:
    reports, labels = generator.make_batch(args.seed, args.n)
    out = Path(args.out)
    write_reports(out / "reports.jsonl", reports)
    write_json(out / "labels.json", labels)
    n_causes = len({v for v in labels.values() if not v.startswith("misc:")})
    print(f"wrote {len(reports)} reports from {n_causes} causes to {out}")


def cmd_make_evalset(args: argparse.Namespace) -> None:
    for i, seed in enumerate(EVAL_SEEDS, start=1):
        args.seed, args.out = seed, str(Path(args.dir) / f"batch_{i:02d}")
        cmd_generate(args)


def cmd_baseline(args: argparse.Namespace) -> None:
    reports = read_reports(Path(args.reports))
    result = baseline.triage_by_top_frame(reports)
    write_json(Path(args.out), result.to_dict())
    print(f"{len(result.groups)} groups written to {args.out}")


def cmd_score(args: argparse.Namespace) -> None:
    batch = Path(args.batch)
    reports = read_reports(batch / "reports.jsonl")
    labels = read_json(batch / "labels.json")
    result = TriageResult.from_dict(read_json(Path(args.result)))
    s = scoring.score(result, reports, labels)
    print(s.headline())
    if args.verbose:
        print_per_cause(s)


def print_per_cause(s: scoring.Score) -> None:
    for cause, info in s.per_cause.items():
        print(f"  {cause:34} {info['reports']:4} reports, {info['share_in_best_group']:.0%} in "
              f"'{info['best_group']}', split across {info['split_across']}")


def cmd_eval_baseline(args: argparse.Namespace) -> None:
    f1s = []
    for batch in sorted(Path(args.dir).glob("batch_*")):
        reports = read_reports(batch / "reports.jsonl")
        labels = read_json(batch / "labels.json")
        s = scoring.score(baseline.triage_by_top_frame(reports), reports, labels)
        f1s.append(s.f1)
        print(f"{batch.name}: {s.headline()}")
    print(f"mean B-cubed F1 over {len(f1s)} batches: {sum(f1s) / len(f1s):.3f}")


# ---------------------------------------------------------------- agent commands

def make_client():
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    import anthropic
    return anthropic.Anthropic(max_retries=5)


def run_one(batch: Path, out: Path, cfg, client) -> dict:
    from .agent import run_agent
    from .report import render

    reports = read_reports(batch / "reports.jsonl")
    out.mkdir(parents=True, exist_ok=True)
    result = run_agent(reports, client, cfg, transcript=out / "transcript.jsonl")
    write_json(out / "result.json", result.to_dict())
    (out / "report.md").write_text(render(result, reports))

    row = {"batch": batch.name, **{k: result.meta[k] for k in ("stopped", "turns", "seconds")},
           "cost_usd": result.meta["usage"]["cost_usd"], "groups": len(result.groups)}
    labels_path = batch / "labels.json"
    if labels_path.exists():
        s = scoring.score(result, reports, read_json(labels_path))
        row.update(f1=round(s.f1, 4), precision=round(s.precision, 4), recall=round(s.recall, 4),
                   top3=round(s.top3_match, 4), true_causes=s.n_true_causes, unassigned=s.n_unassigned)
        print(f"{batch.name}: {s.headline()}")
    print(f"  {row['turns']} turns, {row['seconds']}s, ${row['cost_usd']:.3f}, stopped: {row['stopped']} -> {out}")
    return row


def agent_config(args):
    from .agent import AgentConfig
    return AgentConfig(model=args.model, prompt=args.prompt, effort=args.effort,
                       max_turns=args.max_turns, max_cost_usd=args.max_cost)


def cmd_run(args: argparse.Namespace) -> None:
    batch = Path(args.batch)
    out = Path(args.out) if args.out else Path("results") / f"{args.model}-{args.prompt}" / batch.name
    run_one(batch, out, agent_config(args), make_client())


def cmd_eval(args: argparse.Namespace) -> None:
    cfg = agent_config(args)
    client = make_client()
    run_dir = Path(args.results) / f"{args.model}-{args.prompt}"
    rows, spent = [], 0.0
    for batch in sorted(Path(args.dir).glob("batch_*")):
        if spent > args.budget:
            print(f"stopping, spent ${spent:.2f} which is over the ${args.budget:.2f} budget")
            break
        try:
            row = run_one(batch, run_dir / batch.name, cfg, client)
        except Exception as e:  # keep going, one API failure shouldn't lose the other batches
            print(f"{batch.name}: failed with {type(e).__name__}: {e}")
            continue
        rows.append(row)
        spent += row["cost_usd"]
    summary = {"model": args.model, "prompt": args.prompt, "effort": args.effort, "runs": rows}
    if rows:
        summary["mean"] = {k: round(statistics.mean(r[k] for r in rows), 4)
                           for k in ("f1", "top3", "cost_usd", "seconds", "turns") if all(k in r for r in rows)}
        print(f"mean over {len(rows)} batches: {json.dumps(summary['mean'])}")
    write_json(run_dir / "summary.json", summary)


def cmd_compare(args: argparse.Namespace) -> None:
    f1s, top3s = [], []
    for batch in sorted(Path(args.dir).glob("batch_*")):
        reports = read_reports(batch / "reports.jsonl")
        s = scoring.score(baseline.triage_by_top_frame(reports), reports, read_json(batch / "labels.json"))
        f1s.append(s.f1)
        top3s.append(s.top3_match)
    print("| Method | Batches | Mean B-cubed F1 | Min F1 | Top-3 by users | Cost per batch | Time per batch |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    print(f"| Baseline: first game frame | {len(f1s)} | {statistics.mean(f1s):.3f} | {min(f1s):.3f} | "
          f"{statistics.mean(top3s):.0%} | $0 | <1s |")
    for path in sorted(Path(args.results).glob("*/summary.json")):
        s = read_json(path)
        runs = [r for r in s["runs"] if "f1" in r]
        if not runs:
            continue
        print(f"| {s['model']}, prompt {s['prompt']}, effort {s['effort']} | {len(runs)} | "
              f"{statistics.mean(r['f1'] for r in runs):.3f} | {min(r['f1'] for r in runs):.3f} | "
              f"{statistics.mean(r['top3'] for r in runs):.0%} | ${statistics.mean(r['cost_usd'] for r in runs):.3f} | "
              f"{statistics.mean(r['seconds'] for r in runs):.0f}s |")


# ---------------------------------------------------------------- main

def add_agent_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--model", default="haiku", help="haiku, sonnet, or a full model id")
    p.add_argument("--prompt", default="v2", choices=["v1", "v2"])
    p.add_argument("--effort", default="medium", choices=["low", "medium", "high"])
    p.add_argument("--max-turns", type=int, default=40)
    p.add_argument("--max-cost", type=float, default=1.50, help="stop a single run past this many USD")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="triage", description="Crash report triage")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("generate", help="make one synthetic batch")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--n", type=int, default=500)
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_generate)

    p = sub.add_parser("make-evalset", help="make the fixed eval batches")
    p.add_argument("--dir", default="data/eval")
    p.add_argument("--n", type=int, default=500)
    p.set_defaults(func=cmd_make_evalset)

    p = sub.add_parser("baseline", help="group by top game frame")
    p.add_argument("reports")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_baseline)

    p = sub.add_parser("score", help="score a triage result against a batch's labels")
    p.add_argument("result")
    p.add_argument("batch", help="folder with reports.jsonl and labels.json")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("eval-baseline", help="run and score the baseline on every eval batch")
    p.add_argument("--dir", default="data/eval")
    p.set_defaults(func=cmd_eval_baseline)

    p = sub.add_parser("run", help="run the agent on one batch folder")
    p.add_argument("batch", help="folder with reports.jsonl (labels.json is optional, used for scoring)")
    p.add_argument("--out", help="output folder, default results/<model>-<prompt>/<batch>")
    add_agent_args(p)
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("eval", help="run the agent on every eval batch and score it")
    p.add_argument("--dir", default="data/eval")
    p.add_argument("--results", default="results")
    p.add_argument("--budget", type=float, default=5.0, help="stop starting new batches past this many USD")
    add_agent_args(p)
    p.set_defaults(func=cmd_eval)

    p = sub.add_parser("compare", help="print the results table for the README")
    p.add_argument("--dir", default="data/eval")
    p.add_argument("--results", default="results")
    p.set_defaults(func=cmd_compare)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())
