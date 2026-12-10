# csv-dedupe

Remove duplicate rows from a CSV file — by all columns, or by the key
columns you pick. Zero-dependency Python CLI.

## Install

No install needed. Requires Python 3.8+.

```bash
git clone https://github.com/heyzcx/csv-dedupe.git
cd csv-dedupe
```

## Usage

```bash
# Dedupe on the whole row, write to stdout
python3 csv_dedupe.py data.csv

# Dedupe on email only, keep the last occurrence, write to a file
python3 csv_dedupe.py contacts.csv -k email --keep last -o clean.csv

# Dedupe on several columns, read from stdin
cat trades.csv | python3 csv_dedupe.py - -k symbol,date

# No header row: keys are 1-based column indexes
python3 csv_dedupe.py raw.csv --no-header -k 1,3

# Tab-separated input
python3 csv_dedupe.py data.tsv --delimiter "$(printf '\t')"
```

A summary (`kept N of M rows, removed X duplicate(s)`) goes to stderr,
so stdout stays clean CSV you can pipe. Use `-q` to silence it.

## Options

| Flag | Meaning |
|---|---|
| `-o, --output FILE` | Write to FILE instead of stdout |
| `-k, --keys a,b` | Columns to dedupe on (default: all columns) |
| `--keep first\|last` | Which occurrence to keep (default: `first`) |
| `--no-header` | First row is data; `--keys` are 1-based indexes |
| `--delimiter C` | Field delimiter (default: `,`) |
| `-q, --quiet` | Suppress the stderr summary |

Row order is preserved either way. With `--keep last`, the surviving
rows stay in their original positions.

## Example

```csv
name,email
Ada,ada@example.com
Grace,grace@example.com
Ada Lovelace,ada@example.com
```

```bash
$ python3 csv_dedupe.py people.csv -k email
name,email
Ada,ada@example.com
Grace,grace@example.com
# stderr: kept 2 of 3 rows, removed 1 duplicate(s)
```
