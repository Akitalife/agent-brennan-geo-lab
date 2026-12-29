#!/usr/bin/env python3
"""Validate the replication CSV structure; does not authenticate evidence."""
import csv, sys
from pathlib import Path
from datetime import datetime, timedelta
from urllib.parse import urlsplit

FIELDS = {
    "questions.csv": "question_id,sector,question",
    "observations.csv": "run_id,question_id,question,surface,visible_model,search_mode,session,region,observed_utc,wave,status,entity_coverage,inline_coverage,source_coverage,notes",
    "entities.csv": "run_id,role,ordinal,name,annotation",
    "links.csv": "run_id,kind,ordinal,exact_href,display_label",
}


def read(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS[name].split(","):
            raise ValueError(f"{name}:1: invalid header, expected {FIELDS[name]}")
        for row in reader:
            location = f"{name}:{reader.line_num}"
            if None in row or None in row.values():
                raise ValueError(f"{location}: malformed row")
            yield location, row


def choice(row, field, allowed, where):
    value = row[field]
    if value not in allowed:
        raise ValueError(f"{where}: {field} received {value!r}, expected {', '.join(sorted(allowed))}")
    return value


def positive_integer(row, field, where):
    try:
        value = int(row[field])
        if value > 0:
            return value
    except ValueError:
        pass
    raise ValueError(f"{where}: {field} received {row[field]!r}, expected a positive integer")


def validate(root):
    root = Path(root)
    frozen = {row["question_id"]: row["question"]
              for _, row in read(Path(__file__).resolve().parent, "questions.csv")}
    runs, seen = {}, set()
    coverage = {"complete", "partial", "unassessed"}
    fields = ("entity_coverage", "inline_coverage", "source_coverage")
    statuses = {"completed", "partial", "unavailable", "quota", "error"}
    for location, o in read(root, "observations.csv"):
        i = o["run_id"]
        where = f"{location} (run_id={i!r})"
        if not i.strip() or i in runs:
            raise ValueError(f"{where}: missing or duplicate run_id")
        if o["question_id"] not in frozen:
            raise ValueError(f"{where}: unknown question_id")
        if frozen[o["question_id"]] != o["question"]:
            raise ValueError(f"{where}: question must match questions.csv exactly")
        choice(o, "status", statuses, where)
        for field in fields:
            choice(o, field, coverage, where)
        if not o["surface"].strip():
            raise ValueError(f"{where}: missing surface")
        positive_integer(o, "wave", where)
        if o["observed_utc"]:
            try:
                t = datetime.fromisoformat(o["observed_utc"].replace("Z", "+00:00"))
            except ValueError:
                raise ValueError(f"{where}: invalid observed_utc, expected ISO 8601") from None
            if t.utcoffset() != timedelta(0):
                raise ValueError(f"{where}: observed_utc must be UTC")
        elif not o["notes"].strip():
            raise ValueError(f"{where}: explain unknown observed_utc in notes")
        if o["status"] not in {"completed", "partial"}:
            if not o["notes"].strip():
                raise ValueError(f"{where}: failed runs require a reason in notes")
            for field in fields:
                if o[field] != "unassessed":
                    raise ValueError(f"{where}: {field} must be unassessed for failed runs")
        runs[i] = o

    counts = {}
    for filename, kindkey, kinds in (
        ("entities.csv", "role", {"candidate", "recommended", "other"}),
        ("links.csv", "kind", {"inline", "source_card", "unlinked_control"}),
    ):
        for location, r in read(root, filename):
            i = r["run_id"]
            where = f"{location} (run_id={i!r})"
            if i not in runs or runs[i]["status"] not in {"completed", "partial"}:
                raise ValueError(f"{where}: run_id must reference a completed or partial run")
            kind = choice(r, kindkey, kinds, where)
            ordinal = positive_integer(r, "ordinal", where)
            key = (filename, i, kind, ordinal)
            if key in seen:
                raise ValueError(f"{where}: duplicate ordinal {ordinal} for {kind}")
            seen.add(key)
            if filename == "entities.csv":
                field = "entity_coverage"
                if not r["name"].strip():
                    raise ValueError(f"{where}: missing entity name")
            else:
                field = {"inline": "inline_coverage", "source_card": "source_coverage",
                         "unlinked_control": None}[kind]
                href = r["exact_href"]
                if kind == "unlinked_control" and href:
                    raise ValueError(f"{where}: unlinked control must have empty exact_href")
                if href:
                    try:
                        u = urlsplit(href)
                    except ValueError:
                        raise ValueError(f"{where}: invalid exact_href") from None
                    if (u.scheme not in {"http", "https"} or not u.hostname or
                            u.username or u.password or any(ch.isspace() for ch in href)):
                        raise ValueError(f"{where}: invalid exact_href")
                elif not r["display_label"].strip():
                    raise ValueError(f"{where}: link needs exact_href or display_label")
            if field and runs[i][field] == "unassessed":
                raise ValueError(f"{where}: derived row with unassessed {field}")
            counts[kind] = counts.get(kind, 0) + 1
    print(f"Validated {len(runs)} observation rows; positive derived records: {counts}. Not performance metrics.")


if __name__ == "__main__":
    try:
        validate(sys.argv[1] if len(sys.argv) > 1 else ".")
    except (ValueError, OSError) as e:
        sys.exit(f"INVALID: {e}")
