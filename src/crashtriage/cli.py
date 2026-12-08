from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

from . import baseline, generator, scoring
from .models import TriageResult, read_json, read_reports, write_json, write_reports

EVAL_SEEDS = [11, 22, 33, 44, 55]
HARD_SEEDS = [111, 222, 333, 444, 555]


def cmd_generate(args: argparse.Namespace) -> None:
    reports, labels = generator.make_batch(args.seed, args.n, hard=getattr(args, "hard", False))
    out = Path(args.out)
    write_reports(out / "reports.jsonl", reports)
    write_json(out / "labels.json", labels)
    n_causes = len({v for v in labels.values() if not v.startswith("misc:")})
    print(f"wrote {len(reports)} reports from {n_causes} causes to {out}")


def cmd_make_evalset(args: argparse.Namespace) -> None:
    folder = args.dir or ("data/eval_hard" if args.hard else "data/eval")
    for i, seed in enumerate(HARD_SEEDS if args.hard else EVAL_SEEDS, start=1):
        args.seed, args.out = seed, str(Path(folder) / f"batch_{i:02d}")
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
    out = Path(args.out) if args.out else Path("results/scratch") / f"{args.model}-{args.prompt}" / batch.name
    run_one(batch, out, agent_config(args), make_client())


def set_name(data_dir: str) -> str:
    return Path(data_dir).name


def summarise(rows: list[dict]) -> dict:
    scored = [r for r in rows if "f1" in r]
    if not scored:
        return {}
    f1s = [r["f1"] for r in scored]
    return {
        "runs": len(scored),
        "f1": round(statistics.mean(f1s), 4),
        "f1_sd": round(statistics.stdev(f1s), 4) if len(f1s) > 1 else 0.0,
        "f1_worst": round(min(f1s), 4),
        "top3": round(statistics.mean(r["top3"] for r in scored), 4),
        "cost_usd": round(statistics.mean(r["cost_usd"] for r in scored), 4),
        "seconds": round(statistics.mean(r["seconds"] for r in scored), 1),
        "turns": round(statistics.mean(r["turns"] for r in scored), 1),
        "finished": sum(r["stopped"] == "finished" for r in scored),
    }


def cmd_eval(args: argparse.Namespace) -> None:
    cfg = agent_config(args)
    client = make_client()
    run_dir = Path(args.results) / set_name(args.dir) / f"{args.model}-{args.prompt}"
    batches = sorted(Path(args.dir).glob("batch_*"))
    if not batches:
        sys.exit(f"no batches in {args.dir}, run make-evalset first")
    rows, spent = [], 0.0
    for rep in range(1, args.repeats + 1):
        for batch in batches:
            if spent > args.budget:
                print(f"stopping, spent ${spent:.2f} which is over the ${args.budget:.2f} budget")
                break
            try:
                row = run_one(batch, run_dir / batch.name / f"run_{rep}", cfg, client)
            except Exception as e:  # one API failure shouldn't lose the rest
                print(f"{batch.name} run {rep}: failed with {type(e).__name__}: {e}")
                continue
            row["run"] = rep
            rows.append(row)
            spent += row["cost_usd"]
    summary = {"set": set_name(args.dir), "data_dir": args.dir, "model": args.model, "prompt": args.prompt,
               "effort": args.effort, "repeats": args.repeats, "total_cost_usd": round(spent, 4),
               "mean": summarise(rows), "runs": rows}
    write_json(run_dir / "summary.json", summary)
    print(f"{len(rows)} runs, ${spent:.2f} total: {json.dumps(summary['mean'])}")


def reference_rows(data_dir: Path) -> tuple[dict, dict]:
    from .oracle import oracle_result
    hard = data_dir.name.endswith("hard")
    base, ref = [], []
    for batch in sorted(data_dir.glob("batch_*")):
        reports = read_reports(batch / "reports.jsonl")
        labels = read_json(batch / "labels.json")
        for rows, result in ((base, baseline.triage_by_top_frame(reports)), (ref, oracle_result(reports, hard))):
            s = scoring.score(result, reports, labels)
            rows.append({"f1": s.f1, "top3": s.top3_match, "cost_usd": 0.0, "seconds": 0.0, "turns": 0,
                         "stopped": "finished"})
    return summarise(base), summarise(ref)


def cmd_compare(args: argparse.Namespace) -> None:
    print("| Set | Method | Runs | Mean F1 | SD | Worst run | Top-3 by users | Cost per batch | Time per batch |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for set_dir in sorted(p for p in Path(args.results).iterdir() if p.is_dir() and p.name != "scratch"):
        summaries = [read_json(s) for s in sorted(set_dir.glob("*/summary.json"))]
        if not summaries:
            continue
        base, ref = reference_rows(Path(summaries[0]["data_dir"]))
        print(f"| {set_dir.name} | Baseline: first game frame | {base['runs']} | {base['f1']:.3f} | | "
              f"{base['f1_worst']:.3f} | {base['top3']:.0%} | $0 | <1s |")
        order = {"haiku": 0, "sonnet": 1}
        for s in sorted(summaries, key=lambda s: (order.get(s["model"], 9), s["prompt"])):
            m = s["mean"]
            if not m:
                continue
            print(f"| {set_dir.name} | {s['model']}, prompt {s['prompt']} | {m['runs']} | {m['f1']:.3f} | "
                  f"{m['f1_sd']:.3f} | {m['f1_worst']:.3f} | {m['top3']:.0%} | ${m['cost_usd']:.3f} | {m['seconds']:.0f}s |")
        print(f"| {set_dir.name} | Reference: hand-written rules | {ref['runs']} | {ref['f1']:.3f} | | "
              f"{ref['f1_worst']:.3f} | {ref['top3']:.0%} | | |")


def cmd_failures(args: argparse.Namespace) -> None:
    """Which bugs a config gets wrong across all its runs, and how."""
    config_dir = Path(args.config)
    summary = read_json(config_dir / "summary.json")
    data_dir = Path(summary["data_dir"])
    tally: dict[str, dict] = {}
    for result_path in sorted(config_dir.glob("batch_*/run_*/result.json")):
        batch = result_path.parent.parent.name
        truth = read_json(data_dir / batch / "labels.json")
        outcomes = scoring.cause_outcomes(TriageResult.from_dict(read_json(result_path)), truth)
        for cause, o in outcomes.items():
            t = tally.setdefault(cause, {"runs": 0, "clean": 0, "split": 0, "merged": 0, "merged_with": {}})
            t["runs"] += 1
            t["split"] += o["split"]
            t["merged"] += bool(o["merged_with"])
            t["clean"] += not o["split"] and not o["merged_with"]
            for other in o["merged_with"]:
                t["merged_with"][other] = t["merged_with"].get(other, 0) + 1
    print(f"{config_dir}: per bug, across every run it appeared in")
    for cause, t in sorted(tally.items(), key=lambda kv: kv[1]["clean"] / kv[1]["runs"]):
        merged = ", ".join(f"{c} x{n}" for c, n in sorted(t["merged_with"].items(), key=lambda kv: -kv[1]))
        print(f"  {cause:32} clean {t['clean']:2}/{t['runs']:<2} split {t['split']:2}  merged {t['merged']:2}"
              + (f"  (with {merged})" if merged else ""))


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
    p.add_argument("--hard", action="store_true", help="hard version: no thread names, vaguer asserts, decoy breadcrumbs")
    p.add_argument("--dir", help="default data/eval, or data/eval_hard with --hard")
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
    p.add_argument("--out", help="output folder, default results/scratch/<model>-<prompt>/<batch>")
    add_agent_args(p)
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("eval", help="run the agent on every eval batch and score it")
    p.add_argument("--dir", default="data/eval")
    p.add_argument("--results", default="results")
    p.add_argument("--repeats", type=int, default=1, help="runs per batch, to see how much results vary")
    p.add_argument("--budget", type=float, default=5.0, help="stop starting new runs past this many USD")
    add_agent_args(p)
    p.set_defaults(func=cmd_eval)

    p = sub.add_parser("compare", help="print the results table for the README")
    p.add_argument("--results", default="results")
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("failures", help="which bugs a config splits or merges, across all its runs")
    p.add_argument("config", help="e.g. results/eval/haiku-v2")
    p.set_defaults(func=cmd_failures)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())
