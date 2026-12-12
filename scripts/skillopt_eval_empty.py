"""Evaluate SkillOpt's no-skill baseline on the same tests as eval_six."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import os
from pathlib import Path

from skillopt_eval_six import read_split, run_eval


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference-run", type=Path,
        default=Path("/mnt/data/skillopt-runs/eval_six_20261211_094626"),
        help="Existing eval_six output directory containing officeqa_shared_split.",
    )
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=2)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not Path("scripts/eval_only.py").is_file():
        parser.error("Run from the SkillOpt repository directory.")

    reference_run = args.reference_run.resolve()
    benchmarks = (
        ("officeqa", reference_run / "officeqa_shared_split", 125),
        ("alfworld", Path("data/alfworld_path_split").resolve(), 134),
    )
    for name, split_dir, expected in benchmarks:
        items_path = split_dir / "test/items.json"
        if not items_path.is_file():
            parser.error(f"Missing {name} test split: {items_path}")
        actual = len(read_split(split_dir, "test"))
        if actual != expected:
            parser.error(f"{name}: expected {expected} test items, found {actual}")
        print(f"{name}: {actual} test items from {split_dir}", flush=True)
    if args.dry_run:
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = reference_run.parent / f"eval_empty_{stamp}"
    root.mkdir(parents=True)
    empty_skill = root / "empty_skill.md"
    empty_skill.write_bytes(b"")

    env = os.environ.copy()
    for key in ("NO_PROXY", "no_proxy"):
        env[key] = ",".join(filter(None, ("127.0.0.1", "localhost", env.get(key, ""))))
    env["ALFWORLD_DATA"] = str(Path("data/alfworld").resolve())
    env["OPENAI_COMPATIBLE_API_KEY"] = "local"

    def evaluate(benchmark):
        name, split_dir, n_items = benchmark
        summary = run_eval(name, "empty", empty_skill, split_dir, root / f"{name}_empty", env, n_items)
        return f"| {name} | {n_items} | {summary['hard']:.2%} | {summary['soft']:.2%} |"

    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        rows = list(executor.map(evaluate, benchmarks))

    report = "\n".join([
        "| Benchmark | Test N | Hard | Soft |",
        "|---|---:|---:|---:|",
        *rows,
    ]) + "\n"
    (root / "comparison.md").write_text(report, encoding="utf-8")
    print(report, end="")
    print(f"Saved to {root}")


if __name__ == "__main__":
    main()
