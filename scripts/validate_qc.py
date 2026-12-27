"""Shared contract for the fixed, unquoted foundation TSV."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

HEADER = ["sample_id", "group", "total_reads", "q30_pct"]
INPUT = Path(__file__).resolve().parents[1] / "datasets/synthetic/library_qc.tsv"


def read_libraries(path):
    rows = []
    seen = set()
    with Path(path).open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(reader, None) != HEADER:
            raise ValueError(f"Expected TSV columns in order: {HEADER}")
        for line, fields in enumerate(reader, 2):
            if len(fields) != 4:
                raise ValueError(f"Line {line}: expected four fields")
            sample, group, reads, quality = fields
            if not re.fullmatch(r"[A-Za-z0-9_-]+", sample) or sample in seen:
                raise ValueError(f"Line {line}: invalid or repeated sample_id")
            if group not in {"control", "treated"}:
                raise ValueError(f"Line {line}: unexpected group")
            if not re.fullmatch(r"[0-9]{1,12}", reads):
                raise ValueError(f"Line {line}: expected nonnegative integer total_reads")
            if not re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,6})?", quality) or float(quality) > 100:
                raise ValueError(f"Line {line}: expected q30_pct between 0 and 100")
            seen.add(sample)
            rows.append(dict(sample_id=sample, group=group, total_reads=int(reads),
                             q30_pct=float(quality)))
    if Counter(row["group"] for row in rows) != {"control": 6, "treated": 6}:
        raise ValueError("Foundation fixture requires six libraries per group")
    return rows


if __name__ == "__main__":
    try:
        read_libraries(INPUT)
    except ValueError as error:
        sys.exit(str(error))
