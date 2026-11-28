"""Infer device import order from transfer cohorts and explicit restart evidence."""
from csv import DictReader


# LibraryStore.kt:299-315 sorts source bytes within a single import pass.
# The capture lists paths alphabetically, so it cannot recover row order.
COHORT = {"Existing match": 0, "Copy": 1}
HELD = "Withheld from new transfer"


def read_transfer_ledger(path):
    """Return status and original byte count keyed by kit-relative path."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = DictReader(source)
        required = {"path", "bytes", "decision"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"No transfer ledger header in {path}")

        entries = {}
        for record in reader:
            relative = record["path"]
            status = record["decision"]
            if not relative or relative in entries:
                raise ValueError(f"Missing or repeated transfer path: {relative!r}")
            if status not in COHORT and status != HELD:
                raise ValueError(f"Unknown transfer state for {relative!r}: {status!r}")
            entries[relative] = (status, int(record["bytes"]))
        return entries


def order_device_imports(files, docs_dir, receipts, ledger, resume_last=()):
    """Replay only indexed receipts, grouped by inferred import pass."""
    resume = {path: position for position, path in enumerate(resume_last)}
    if len(resume) != len(resume_last) or resume.keys() - receipts.keys():
        raise ValueError("Resume paths must be distinct indexed receipt paths")

    allowed = {}
    for relative in receipts:
        if relative not in ledger or ledger[relative][0] == HELD:
            raise ValueError(f"Device receipt has no matching transfer cohort: {relative}")
        status, size = ledger[relative]
        if relative in resume and status != "Copy":
            raise ValueError(f"Resume path is outside the copy cohort: {relative}")
        allowed[relative] = (2 if relative in resume else COHORT[status], size)

    def order_key(file):
        path, size, _ = file
        relative = path.relative_to(docs_dir).as_posix()
        cohort, expected_size = allowed[relative]
        if expected_size != size:
            raise ValueError(f"Original byte count differs from transfer ledger: {relative}")
        return cohort, resume.get(relative, 0), size, relative

    selected = [file for file in files if file[0].relative_to(docs_dir).as_posix() in receipts]
    return sorted(selected, key=order_key)
