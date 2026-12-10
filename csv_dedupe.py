#!/usr/bin/env python3
"""Deduplicate CSV rows by all columns or by selected key columns.

Zero dependencies, Python 3.8+.
"""
import argparse
import csv
import sys


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        prog="csv-dedupe",
        description="Remove duplicate CSV rows, keeping the first or last occurrence.",
    )
    p.add_argument("input", help="input CSV file, or - for stdin")
    p.add_argument("-o", "--output", help="output CSV file (default: stdout)")
    p.add_argument(
        "-k", "--keys",
        help="comma-separated column names to dedupe on (default: all columns)",
    )
    p.add_argument(
        "--keep", choices=["first", "last"], default="first",
        help="which occurrence to keep (default: first)",
    )
    p.add_argument("--no-header", action="store_true",
                   help="treat the first row as data; keys are 1-based column indexes")
    p.add_argument("--delimiter", default=",", help="field delimiter (default: ,)")
    p.add_argument("-q", "--quiet", action="store_true",
                   help="do not print the removed-count summary to stderr")
    return p.parse_args(argv)


def dedupe(rows, key_indexes, keep):
    """Return (kept_rows, removed_count), preserving original order."""
    if keep == "first":
        seen, kept = set(), []
        for row in rows:
            key = tuple(row[i] if i < len(row) else "" for i in key_indexes)
            if key not in seen:
                seen.add(key)
                kept.append(row)
        return kept, len(rows) - len(kept)
    # keep last: remember the last index for each key, emit in original order
    last_index = {}
    for idx, row in enumerate(rows):
        key = tuple(row[i] if i < len(row) else "" for i in key_indexes)
        last_index[key] = idx
    keep_idx = set(last_index.values())
    kept = [row for idx, row in enumerate(rows) if idx in keep_idx]
    return kept, len(rows) - len(kept)


def main(argv=None):
    args = parse_args(argv)
    if len(args.delimiter) != 1:
        print("error: --delimiter must be a single character", file=sys.stderr)
        return 2

    fin = sys.stdin if args.input == "-" else open(
        args.input, newline="", encoding="utf-8-sig")
    try:
        rows = list(csv.reader(fin, delimiter=args.delimiter))
    finally:
        if fin is not sys.stdin:
            fin.close()

    if not rows:
        print("error: input is empty", file=sys.stderr)
        return 1

    if args.no_header:
        header, data = None, rows
        width = max(len(r) for r in data)
        if args.keys:
            try:
                key_indexes = [int(k.strip()) - 1 for k in args.keys.split(",")]
            except ValueError:
                print("error: with --no-header, --keys must be 1-based indexes",
                      file=sys.stderr)
                return 2
            if any(i < 0 or i >= width for i in key_indexes):
                print(f"error: key index out of range (1..{width})", file=sys.stderr)
                return 2
        else:
            key_indexes = list(range(width))
    else:
        header, data = rows[0], rows[1:]
        if args.keys:
            names = [k.strip() for k in args.keys.split(",")]
            missing = [n for n in names if n not in header]
            if missing:
                print(f"error: column(s) not found: {', '.join(missing)} "
                      f"(header: {', '.join(header)})", file=sys.stderr)
                return 2
            key_indexes = [header.index(n) for n in names]
        else:
            key_indexes = list(range(len(header)))

    kept, removed = dedupe(data, key_indexes, args.keep)

    fout = sys.stdout if not args.output else open(
        args.output, "w", newline="", encoding="utf-8")
    try:
        writer = csv.writer(fout, delimiter=args.delimiter)
        if header is not None:
            writer.writerow(header)
        writer.writerows(kept)
    finally:
        if fout is not sys.stdout:
            fout.close()

    if not args.quiet:
        print(f"kept {len(kept)} of {len(data)} rows, removed {removed} duplicate(s)",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
