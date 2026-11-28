"""Regenerate the Android historic-document list from the kit manifest."""

import json
from pathlib import Path, PurePosixPath


HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1] / "android/app/src/main/assets/library/historic.json"


def main() -> None:
    manifest = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    filenames = sorted({
        PurePosixPath(entry["file"]).name
        for entry in manifest["entries"]
        if "historic" in entry["flags"]
    })
    ASSET.write_text(json.dumps(filenames, indent=2, ensure_ascii=False) + "\n",
                     encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
