"""CSV validation against a declarative spec. Stdlib only."""
from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
TRUE = {"true", "false", "yes", "no", "1", "0", "y", "n"}


@dataclass(frozen=True)
class Issue:
    row: int          # 1-based data row (header is row 0)
    column: str
    code: str         # missing_column | extra_column | required | type | unique | regex | min | max | enum
    message: str

    def __str__(self) -> str:
        where = f"row {self.row}, " if self.row else ""
        return f"{where}{self.column}: {self.message}"


def _check_type(kind: str, v: str) -> str | None:
    try:
        if kind == "int":
            int(v.strip())
        elif kind == "float":
            float(v.strip())
        elif kind == "email":
            if not EMAIL.match(v.strip()):
                return "not a valid email"
        elif kind == "date":
            date.fromisoformat(v.strip()[:10])
        elif kind == "bool":
            if v.strip().lower() not in TRUE:
                return "not a boolean (true/false/yes/no/1/0)"
    except ValueError:
        return f"not a valid {kind}"
    return None


def validate(text: str, spec: dict) -> list[Issue]:
    cols: dict[str, dict] = spec.get("columns", {})
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    header = [h.strip() for h in (reader.fieldnames or [])]
    issues: list[Issue] = []
    for name in cols:
        if name not in header:
            issues.append(Issue(0, name, "missing_column", "column is missing from the file"))
    if not spec.get("allow_extra_columns", True):
        for h in header:
            if h not in cols:
                issues.append(Issue(0, h, "extra_column", "column is not in the spec"))
    seen: dict[str, dict[str, int]] = {name: {} for name, c in cols.items() if c.get("unique")}
    for i, rec in enumerate(reader, start=1):
        rec = {(k or "").strip(): (v or "") for k, v in rec.items()}
        for name, c in cols.items():
            if name not in header:
                continue
            v = rec.get(name, "")
            if v.strip() == "":
                if c.get("required"):
                    issues.append(Issue(i, name, "required", "value is required"))
                continue
            kind = c.get("type", "str")
            if kind != "str":
                err = _check_type(kind, v)
                if err:
                    issues.append(Issue(i, name, "type", err))
                    continue
            if "regex" in c and not re.search(c["regex"], v):
                issues.append(Issue(i, name, "regex", f"does not match {c['regex']}"))
            if "enum" in c and v not in c["enum"]:
                issues.append(Issue(i, name, "enum", f"must be one of {c['enum']}"))
            if kind in ("int", "float"):
                n = float(v)
                if "min" in c and n < c["min"]:
                    issues.append(Issue(i, name, "min", f"{v} is below {c['min']}"))
                if "max" in c and n > c["max"]:
                    issues.append(Issue(i, name, "max", f"{v} is above {c['max']}"))
            if name in seen:
                key = v.strip().lower()
                if key in seen[name]:
                    issues.append(Issue(i, name, "unique", f"duplicate of row {seen[name][key]}"))
                else:
                    seen[name][key] = i
    return issues


def validate_file(csv_path: str | Path, spec_path: str | Path) -> list[Issue]:
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    return validate(Path(csv_path).read_text(encoding="utf-8"), spec)
