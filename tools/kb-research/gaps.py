"""Pull every gap from Fable's knowledge map (section 5) into one list (kb-research-1, owner 2026-12-03).

Owner, 2026-12-03, asked where the gap sources come from and answered "We should have them": where no government
source exists, the best free non-government source fills the gap, labelled as such. Each gap entry in section 5 is
"- **Domain / Topic**: why there is no government source", optionally followed by "  - Best free non-government
option (...): ..." and "  - Note: ...".

    python -I tools/kb-research/gaps.py

Writes docs/kb-research/gaps.json (one record per gap entry, in map order).
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "docs" / "kb-research"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    lines = (KB / "fable" / "knowledge-map.md").read_text(encoding="utf-8").splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("## 5."))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## "))
    gaps, cur = [], None
    for l in lines[start:end]:
        m = re.match(r"^- \*\*(.+?)\*\*:\s*(.*)$", l)
        if m:
            cur = {"topic": m.group(1).strip(), "gap": m.group(2).strip(), "option": "", "notes": []}
            gaps.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"^\s+- Best free non-government option[^:]*:\s*(.*)$", l)
        if m:
            cur["option"] = m.group(1).strip()
            continue
        m = re.match(r"^\s+- Note:\s*(.*)$", l)
        if m:
            cur["notes"].append(m.group(1).strip())
    for i, g in enumerate(gaps, 1):
        g["id"] = f"G{i:03d}"
    (KB / "gaps.json").write_text(json.dumps(gaps, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                  newline="\n")
    with_option = [g for g in gaps if g["option"] and not g["option"].lower().startswith("none")]
    print(f"{len(gaps)} gap entries; {len(with_option)} name a non-government option")


if __name__ == "__main__":
    main()
