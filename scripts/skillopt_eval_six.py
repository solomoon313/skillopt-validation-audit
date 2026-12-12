"""Run a paired evaluation of three SkillOpt selection splits per benchmark."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Lock


VERSIONS = ("original", "seed42", "seed43")
MODEL = "Qwen/Qwen3.8-27B"
ENDPOINT = "http://127.0.0.1:18080/v1"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_split(root, split):
    return read_json(root / split / "items.json")


def office_uid(row):
    return row.get("uid") or row["id"]


def find_skills(runs_root, benchmark, split_paths):
    matches = {label: [] for label in VERSIONS}
    for run in sorted(runs_root.glob(f"{benchmark}_qwen38_27b_*")):
        config = run / "config.json"
        skill = run / "best_skill.md"
        if not config.is_file() or not skill.is_file():
            continue
        cfg = read_json(config)
        if cfg.get("target_model") != MODEL or not cfg.get("split_dir"):
            continue
        actual_split = Path(cfg["split_dir"]).resolve()
        for label, expected in zip(VERSIONS, split_paths):
            if actual_split == expected.resolve():
                matches[label].append(skill)

    for label, paths in matches.items():
        if len(paths) != 1:
            listing = ", ".join(str(path) for path in paths) or "none"
            raise SystemExit(
                f"{benchmark} {label}: expected one best_skill.md, found {listing}. "
                f"Specify all three paths with --{benchmark} in original/seed42/seed43 order."
            )
    return [matches[label][0] for label in VERSIONS]


def run_eval(benchmark, label, skill, split_dir, out_dir, env, expected_n):
    out_dir.mkdir(parents=True)
    command = [
        sys.executable, "-u", "-m", "scripts.eval_only",
        "--config", f"configs/{benchmark}/default.yaml",
        "--skill", str(skill), "--split", "valid_unseen",
        "--cfg-options", "model.backend=openai_compatible",
        f"model.openai_compatible_base_url={ENDPOINT}", f"model.target={MODEL}",
        f"env.split_dir={split_dir}", "evaluation.test_env_num=0",
        f"env.out_root={out_dir}",
    ]
    print(f"\n=== {benchmark} {label} ({expected_n} items) ===", flush=True)
    with (out_dir / "eval.log").open("w", encoding="utf-8") as log:
        with subprocess.Popen(
            command, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        ) as process:
            for line in process.stdout:
                print(f"[{benchmark} {label}] {line}", end="", flush=True)
                log.write(line)
                log.flush()
            if process.wait() != 0:
                raise SystemExit(f"{benchmark} {label} failed. See {out_dir / 'eval.log'}")

    summary = read_json(out_dir / "eval_summary.json")
    if summary["n_items"] != expected_n:
        raise SystemExit(f"{out_dir}: expected {expected_n} results, got {summary['n_items']}")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, default=Path("/mnt/data/skillopt-runs"))
    parser.add_argument("--splits-root", type=Path, default=Path("/mnt/data/skillopt-splits"))
    parser.add_argument("--out-root", type=Path)
    parser.add_argument("--officeqa", type=Path, nargs=3, metavar="SKILL")
    parser.add_argument("--alfworld", type=Path, nargs=3, metavar="SKILL")
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=1,
                        help="1 runs sequentially; 2 runs one lane per benchmark")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not Path("scripts/eval_only.py").is_file():
        parser.error("Run from the SkillOpt repository directory.")

    office_src = [
        Path("data/officeqa_split"),
        args.splits_root / "new_val_seed42/officeqa",
        args.splits_root / "new_val_seed43/officeqa",
    ]
    alf_src = [
        Path("data/alfworld_path_split"),
        args.splits_root / "new_val_seed42/alfworld",
        args.splits_root / "new_val_seed43/alfworld",
    ]
    office_skills = args.officeqa or find_skills(args.runs_root, "officeqa", office_src)
    alf_skills = args.alfworld or find_skills(args.runs_root, "alfworld", alf_src)

    office_tests = [read_split(path, "test") for path in office_src]
    common_ids = set.intersection(*[{office_uid(row) for row in test} for test in office_tests])
    office_test = [row for row in office_tests[0] if office_uid(row) in common_ids]
    selection_ids = {office_uid(row) for path in office_src for row in read_split(path, "val")}
    if not office_test or common_ids & selection_ids:
        raise SystemExit("OfficeQA common test is empty or overlaps a selection split.")

    alf_tests = [{row["gamefile"] for row in read_split(path, "test")} for path in alf_src]
    if len(alf_tests[0]) != 134 or any(test != alf_tests[0] for test in alf_tests[1:]):
        raise SystemExit("The three ALFWorld splits must share the same 134 test games.")

    batches = [
        ("officeqa", office_skills, len(office_test)),
        ("alfworld", alf_skills, 134),
    ]
    for benchmark, skills, n_items in batches:
        print(f"{benchmark}: {n_items} test items per skill", flush=True)
        for label, skill in zip(VERSIONS, skills):
            if not skill.is_file():
                raise SystemExit(f"Missing {benchmark} {label} skill: {skill}")
            print(f"  {label}: {skill}", flush=True)
    if args.dry_run:
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = (args.out_root or args.runs_root / f"eval_six_{stamp}").resolve()
    root.mkdir(parents=True)
    shared_split = root / "officeqa_shared_split"
    for split in ("train", "val"):
        target = shared_split / split / "items.json"
        target.parent.mkdir(parents=True)
        shutil.copyfile(office_src[0] / split / "items.json", target)
    target = shared_split / "test/items.json"
    target.parent.mkdir()
    target.write_text(json.dumps(office_test, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    snapshots = root / "skills"
    snapshots.mkdir()
    for benchmark, skills, _ in batches:
        for label, skill in zip(VERSIONS, skills):
            shutil.copyfile(skill, snapshots / f"{benchmark}_{label}.md")

    env = os.environ.copy()
    for key in ("NO_PROXY", "no_proxy"):
        env[key] = ",".join(filter(None, ("127.0.0.1", "localhost", env.get(key, ""))))
    env["ALFWORLD_DATA"] = str(Path("data/alfworld").resolve())
    env["OPENAI_COMPATIBLE_API_KEY"] = "local"

    header = [
        "| Benchmark | Selection split | Test N | Hard | Soft | Delta hard vs original |",
        "|---|---|---:|---:|---:|---:|",
    ]
    rows = {benchmark: [] for benchmark, _, _ in batches}
    comparison_path = root / "comparison.md"
    comparison_lock = Lock()

    def evaluate_benchmark(batch):
        benchmark, _, n_items = batch
        split_dir = shared_split if benchmark == "officeqa" else alf_src[0]
        for label in VERSIONS:
            name = f"{benchmark}_{label}"
            summary = run_eval(
                benchmark, label, snapshots / f"{name}.md", split_dir,
                root / name, env, n_items,
            )
            hard, soft = summary["hard"], summary["soft"]
            if label == "original":
                original_hard = hard
            row = (
                f"| {benchmark} | {label} | {n_items} | {hard:.2%} | {soft:.2%} | "
                f"{(hard - original_hard) * 100:+.2f} pp |"
            )
            with comparison_lock:
                rows[benchmark].append(row)
                lines = header + [entry for entries in rows.values() for entry in entries]
                comparison_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if args.jobs == 1:
        for batch in batches:
            evaluate_benchmark(batch)
    else:
        with ThreadPoolExecutor(max_workers=2) as executor:
            list(executor.map(evaluate_benchmark, batches))

    print(comparison_path.read_text(encoding="utf-8"), end="")
    print(f"\nSaved to {comparison_path}")


if __name__ == "__main__":
    main()
