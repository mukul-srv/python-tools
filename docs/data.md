# Data and ZIP tools

Run from the repository root with Python 3.9 or newer. No packages needed. Text inputs are UTF-8 (optional BOM). Choose new output files in existing folders; the tools refuse to replace files.

```powershell
python tools/data.py clean raw.csv clean.csv
python tools/data.py merge january.csv february.csv combined.csv
python tools/data.py json compact.json pretty.json
python tools/data.py diff old.txt new.txt changes.diff
```

- `clean` trims surrounding whitespace in each field, including headers, and removes empty rows. It keeps duplicates.
- `merge` appends rows in input order, writing the header once. Headers must match exactly. Both CSV commands expect comma-separated rows with unique, nonempty column names and a consistent field count.
- `json` uses two spaces and keeps key order. Duplicate keys and nonfinite numbers fail. Decimal numbers use Python floating-point precision; avoid this for exact decimals.
- `diff` writes a unified diff, ignoring differences between Windows and Unix line endings. An empty file means no changes.

## Personal inventory

```powershell
python tools/data.py add home.db "USB cable" --quantity 3 --location "Desk drawer"
python tools/data.py search home.db cable
```

Use a dedicated local SQLite file. `add` creates it if needed and appends a row each time (default quantity 1, blank location). `search` opens it read-only and prints tab-separated name, quantity and location. It matches literal substrings in names and locations, ignoring ASCII case.

## Extract a folder of ZIPs

```powershell
python tools/unzip.py downloads extracted
```

`downloads/photos.zip` becomes `extracted/photos/`. Omit the destination to extract beside each ZIP. Only top-level ZIP files are processed. Existing target folders, unsafe paths, symbolic link entries, duplicate member names (case-insensitive), and archives exceeding 10,000 entries or 1 GiB expanded are rejected. The batch continues after errors and exits nonzero if any ZIP failed. Use a destination you control; the limits are per archive, not a total disk budget.
