"""Rebuild evaluation split directories from a prepared SkillOpt checkout."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifests = Path(__file__).resolve().parents[1] / "splits"

    for benchmark, source_name in (
        ("officeqa", "officeqa_split"),
        ("alfworld", "alfworld_path_split"),
    ):
        source = Path("data") / source_name
        manifest = json.loads((manifests / f"{benchmark}.json").read_text(encoding="utf-8"))
        original = {
            split: json.loads((source / split / "items.json").read_text(encoding="utf-8-sig"))
            for split in ("train", "val", "test")
        }

        for version in ("seed42", "seed43"):
            val_ids = set(manifest["validation"][version])
            splits = original.copy()
            if benchmark == "officeqa":
                pool = original["val"] + original["test"]
                splits["val"] = [row for row in pool if (row.get("uid") or row["id"]) in val_ids]
                splits["test"] = [row for row in pool if (row.get("uid") or row["id"]) not in val_ids]
            else:
                splits["val"] = [
                    {"id": f"val:{index:04d}", "gamefile": f"json_2.1.1/{path}"}
                    for index, path in enumerate(manifest["validation"][version])
                ]

            if len(splits["val"]) != len(val_ids):
                parser.error(f"{benchmark} {version} validation IDs do not match the source split")

            destination = args.output / f"new_val_{version}" / benchmark
            for split, rows in splits.items():
                path = destination / split / "items.json"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"{benchmark} {version}: {destination}")


if __name__ == "__main__":
    main()
