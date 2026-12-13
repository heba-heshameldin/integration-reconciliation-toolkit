"""Compare two CSV exports without joining duplicate keys."""
import argparse
import csv
import json
import sys
from decimal import Decimal, InvalidOperation, localcontext
from collections import defaultdict


def number(value):
    try:
        result = Decimal(value)
    except InvalidOperation:
        raise ValueError("invalid decimal") from None
    if not result.is_finite() or abs(result.as_tuple().exponent) > 20 or len(result.as_tuple().digits) > 40:
        raise ValueError("expected a finite decimal (40 digits, exponent within +/-20)")
    return result


def read(path, keys, fields):
    rows = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if not header or len(set(header)) != len(header) or any(not h.strip() for h in header):
            raise ValueError(f"{path}: empty or duplicate header")
        for col in keys + fields:
            if col not in header:
                raise ValueError(f"{path}: missing column {col}")
        for row in reader:
            key = tuple((row[k] or "").strip() for k in keys)
            if None in row or None in row.values() or not all(key):
                raise ValueError(f"{path}:{reader.line_num}: malformed row or empty key")
            try:
                rows[key].append([number(row[f]) for f in fields])
            except ValueError as exc:
                raise ValueError(f"{path}:{reader.line_num}: {exc}") from None
    return rows


def compare(left, right, fields, tolerance):
    if tolerance < 0:
        raise ValueError("negative tolerance")
    issues = []
    keys = sorted(left.keys() | right.keys())
    for key in keys:
        a, b = left.get(key, []), right.get(key, [])
        problems = []
        for side, group in (("source", a), ("target", b)):
            if len(group) != 1:
                problems.append(("missing_" if not group else "duplicate_") + side)
        changes = []
        if not problems:
            with localcontext() as ctx:
                ctx.prec = 90
                for field, x, y in zip(fields, a[0], b[0]):
                    if abs(x-y) > tolerance:
                        changes.append(dict(field=field, source=str(x), target=str(y), delta=str(y-x)))
            if changes:
                problems.append("mismatch")
        if problems:
            issues.append(dict(key=list(key), counts=[len(a), len(b)], problems=problems, changes=changes))
    return dict(keys=len(keys), matched=len(keys)-len(issues), issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("target")
    for arg in ("--key", "--amount"):
        parser.add_argument(arg, action="append", required=True, metavar="SOURCE[:TARGET]")
    parser.add_argument("--tolerance", default="0")
    args = parser.parse_args()
    def columns(items, side):
        return [item.split(":", 1)[-1 if side else 0] for item in items]
    try:
        tables = [read(path, columns(args.key, i), columns(args.amount, i))
                  for i, path in enumerate((args.source, args.target))]
        report = compare(*tables, args.amount, number(args.tolerance))
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    sys.exit(main())
