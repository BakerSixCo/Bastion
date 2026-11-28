"""Compare a mirror batch JSON result with Lane A's KitRetrievalEval log."""

from argparse import ArgumentParser
import json
from pathlib import Path
import re


# ai/KitRetrievalEvalTest.kt:54–69: answerable rows log the first three distinct
# filenames among five passages. Unanswerable rows log the full distinct list.
DEVICE_ROW = re.compile(
    r"\bKitRetrievalEval(?:\(\s*\d+\))?:\s+"
    r"(HIT|MISS|UNANSWERABLE) (\S+) \| .*?\b(top3|files)=\[(.*)\]\s*$"
)


def read_device(log: str) -> dict[str, tuple[bool | None, list[str]]]:
    cases = {}
    for line in log.splitlines():
        match = DEVICE_ROW.search(line)
        if match is None:
            continue
        state, case_id, field, files = match.groups()
        if field != ("files" if state == "UNANSWERABLE" else "top3"):
            raise ValueError(f"Unexpected device filename list for {case_id}")
        if case_id in cases:
            raise ValueError(f"Multiple device rows for {case_id}. Select one run.")
        top3 = files.split(", ")[:3] if files else []
        cases[case_id] = (None if state == "UNANSWERABLE" else state == "HIT", top3)
    return cases


def compare_cases(mirror: dict, device: dict) -> dict:
    cases = mirror["cases"]
    mirror_ids = {row["id"] for row in cases}
    if len(mirror_ids) != len(cases):
        raise ValueError("Repeated case IDs in mirror JSON.")
    if mirror_ids != device.keys():
        mirror_only = ", ".join(sorted(mirror_ids - device.keys()))
        device_only = ", ".join(sorted(device.keys() - mirror_ids))
        raise ValueError(f"Different case IDs (mirror only: {mirror_only}; device only: {device_only}).")
    if not cases:
        raise ValueError("No cases to compare.")
    rows = []
    for row in cases:
        case_id = row["id"]
        mirror_files = row["top3"]
        device_hit, device_files = device[case_id]
        mirror_set = set(mirror_files)
        device_set = set(device_files)
        if (row["hit"] is None) != (device_hit is None):
            raise ValueError(f"Different expectation status for {case_id}.")
        rows.append({
            "id": case_id,
            "topic": row["topic"],
            "mirror_hit": row["hit"],
            "device_hit": device_hit,
            "mirror_top3": mirror_files,
            "device_top3": device_files,
            "set_match": mirror_set == device_set,
            "ordered_match": mirror_files == device_files,
            "mirror_only": [name for name in mirror_files if name not in device_set],
            "device_only": [name for name in device_files if name not in mirror_set],
        })
    matches = sum(row["set_match"] for row in rows)
    return {
        "cases": rows,
        "matches": matches,
        "ordered_matches": sum(row["ordered_match"] for row in rows),
        "total": len(rows),
        "agreement": matches / len(rows),
    }


def print_markdown(comparison: dict) -> None:
    matches, total = comparison["matches"], comparison["total"]
    print(f"Filename set agreement {matches}/{total} ({comparison['agreement']:.1%}).")
    print(f"Ordered agreement {comparison['ordered_matches']}/{total}.")
    print()
    print("| Case | Device top 3 | Mirror top 3 | File set |")
    print("| --- | --- | --- | --- |")
    for row in comparison["cases"]:
        device = "<br>".join(row["device_top3"]) or "—"
        mirror = "<br>".join(row["mirror_top3"]) or "—"
        agreement = "Match" if row["set_match"] else "Different"
        print(f"| {row['id']} | {device} | {mirror} | {agreement} |")


def main() -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mirror", type=Path, help="Mirror --batch JSON result")
    parser.add_argument("device_log", type=Path, help="KitRetrievalEval logcat capture")
    parser.add_argument("--json", action="store_true", help="Emit structured comparison")
    args = parser.parse_args()
    try:
        mirror = json.loads(args.mirror.read_text(encoding="utf-8-sig"))
        device = read_device(args.device_log.read_text(encoding="utf-8-sig"))
        comparison = compare_cases(mirror, device)
    except (KeyError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(comparison, indent=2))
    else:
        print_markdown(comparison)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
