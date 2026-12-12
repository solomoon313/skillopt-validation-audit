"""Evaluate the two initial SkillOpt skills and summarize all five conditions."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import os
from pathlib import Path
import shutil

from skillopt_eval_six import VERSIONS, read_json, read_split, run_eval


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference-run", type=Path,
        default=Path("/mnt/data/skillopt-runs/eval_six_20261211_094626"),
        help="Existing eval_six directory with the shared OfficeQA test split.",
    )
    parser.add_argument("--empty-run", type=Path, help="Existing eval_empty directory.")
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=2)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not Path("scripts/eval_only.py").is_file():
        parser.error("Run from the SkillOpt repository directory.")

    reference_run = args.reference_run.resolve()
    office_split = reference_run / "officeqa_shared_split"
    benchmarks = (
        ("officeqa", office_split, 125),
        ("alfworld", Path("data/alfworld_path_split").resolve(), 134),
    )

    initial_skills = {}
    for name, split_dir, expected in benchmarks:
        initial_skill = Path(f"skillopt/envs/{name}/skills/initial.md").resolve()
        if not initial_skill.is_file():
            parser.error(f"Missing {name} initial skill: {initial_skill}")
        if not (split_dir / "test/items.json").is_file():
            parser.error(f"Missing {name} test split: {split_dir / 'test/items.json'}")
        actual = len(read_split(split_dir, "test"))
        if actual != expected:
            parser.error(f"{name}: expected {expected} test items, found {actual}")
        initial_skills[name] = initial_skill
        print(f"{name}: {actual} test items from {split_dir}")
        print(f"  initial skill: {initial_skill}")

    empty_runs = (
        [args.empty_run.resolve()] if args.empty_run
        else sorted(reference_run.parent.glob("eval_empty_*"))
    )
    matched_empty_runs = []
    for directory in empty_runs:
        log = directory / "officeqa_empty/eval.log"
        if log.is_file() and f"(from {office_split})" in log.read_text(encoding="utf-8"):
            matched_empty_runs.append(directory)
    if args.empty_run and not matched_empty_runs:
        parser.error("--empty-run must have an OfficeQA eval.log for the reference test split.")
    if len(matched_empty_runs) > 1:
        parser.error("Multiple no-skill evaluations match. Select one with --empty-run.")
    empty_run = next(iter(matched_empty_runs), None)
    print(f"No-skill results: {empty_run or 'pending (no matching eval_empty run)'}")

    if args.dry_run:
        return

    root = reference_run.parent / f"eval_initial_{datetime.now():%Y%m%d_%H%M%S}"
    root.mkdir()
    for name, skill in initial_skills.items():
        shutil.copyfile(skill, root / f"{name}_initial.md")

    env = os.environ.copy()
    for key in ("NO_PROXY", "no_proxy"):
        env[key] = ",".join(filter(None, ("127.0.0.1", "localhost", env.get(key, ""))))
    env["ALFWORLD_DATA"] = str(Path("data/alfworld").resolve())
    env["OPENAI_COMPATIBLE_API_KEY"] = "local"

    def evaluate(benchmark):
        name, split_dir, n_items = benchmark
        return run_eval(
            name, "initial", root / f"{name}_initial.md", split_dir,
            root / f"{name}_initial", env, n_items,
        )

    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        initial_results = list(executor.map(evaluate, benchmarks))

    rows = [
        "| Benchmark | Test N | Condition | Hard | Soft |",
        "|---|---:|---|---:|---:|",
    ]
    for (name, _, n_items), initial_result in zip(benchmarks, initial_results):
        empty_summary = empty_run / f"{name}_empty/eval_summary.json" if empty_run else None
        results = [
            ("No skill", empty_summary),
            ("Initial skill", root / f"{name}_initial/eval_summary.json"),
        ]
        results.extend(
            (f"Best skill {index} ({label})", reference_run / f"{name}_{label}/eval_summary.json")
            for index, label in enumerate(VERSIONS, 1)
        )
        for condition, summary_path in results:
            if condition == "Initial skill":
                summary = initial_result
            else:
                summary = read_json(summary_path) if summary_path and summary_path.is_file() else None
            if summary is None:
                rows.append(f"| {name} | {n_items} | {condition} | Pending | Pending |")
                continue
            if summary["n_items"] != n_items or summary["split"] != "valid_unseen":
                raise SystemExit(f"Unexpected test split or item count in {summary_path}")
            rows.append(f"| {name} | {n_items} | {condition} | {summary['hard']:.2%} | {summary['soft']:.2%} |")

    report = "\n".join(rows) + "\n"
    comparison_path = root / "comparison.md"
    comparison_path.write_text(report, encoding="utf-8")
    print(report, end="")
    print(f"Saved to {comparison_path}")


if __name__ == "__main__":
    main()
