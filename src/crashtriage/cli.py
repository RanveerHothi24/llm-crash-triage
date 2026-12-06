from __future__ import annotations

import argparse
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

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())
