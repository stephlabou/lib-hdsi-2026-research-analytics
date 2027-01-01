"""
Convert an OpenAlex web-export CSV into tidy tables (one value per row).

Why this is needed: the export has one row per work, but authors, countries,
institutions, funders and ROR IDs are packed into single cells separated by "|"
(for example "Ann Lee|Bo Chen|Cy Diaz"). This script splits those cells into
their own tables. See example_search.ipynb for a before/after demonstration.

How to run (from the folder containing this script):
    python3 convert_export.py                      # uses the newest CSV in data/
    python3 convert_export.py data/my_export.csv   # or name the file

Tables are written to data/tables/ (data/ is in .gitignore). Re-running overwrites them.
All tables share the "Work ID" column, so they can be joined back together.
"""

import sys
import time
from pathlib import Path
try:
    import pandas as pd
except ModuleNotFoundError:
    raise SystemExit("pandas is not installed. Follow 'Before you start' in the README: "
                     "activate the environment, then run: pip install -r requirements.txt")
BASE_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
OUTPUT_DIR = BASE_DIR / "data" / "tables"
CHUNK_SIZE = 10_000   # works per chunk; the full export is ~700 MB, too big to load at once

WORK_COLUMNS = ["Work ID", "DOI", "Title", "Year", "Type", "Citation count",
                "Open access", "Open Access status", "Source", "Source IDs",
                "Domain", "Field", "Topic", "Is paratext", "Retracted"]

# table name -> (export columns to split, new column names, which of them holds IDs (or None))
# Columns in one table are matched by position, so they must have the same number of entries.
# Country and ROR ID do not match authors or institutions, so each gets its own table.
SPLIT_TABLES = {
    "work_authors":      (["Author", "Author IDs", "ORCID"], ["Author", "Author ID", "ORCID"], None),
    "work_countries":    (["Country"], ["Country"], None),
    "work_rors":         (["ROR ID"], ["ROR ID"], None),
    "work_institutions": (["Institution", "Institution IDs"], ["Institution", "Institution ID"], 1),
    "work_funders":      (["Funder", "Funder IDs"], ["Funder", "Funder ID"], 1),
}
NEEDED_COLUMNS = WORK_COLUMNS + [c for cols, _, _ in SPLIT_TABLES.values() for c in cols]


def split_cell(value):
    """'a|b||d' -> ['a','b','','d'] (blank slots are kept so positions stay aligned)."""
    return [] if pd.isna(value) else str(value).split("|")


def explode(df, columns, new_names, id_col):
    """One row per value. Returns (table, problems).

    If a work's columns have different numbers of entries, they can't be matched by position:
    the work is skipped, or if id_col is given, kept with only the IDs (other columns blank).
    `problems` lists those works as (Work ID, outcome, entries per column)."""
    rows, problems = [], []
    for work_id, *cells in zip(df["Work ID"], *(df[c] for c in columns)):
        lists = [split_cell(c) for c in cells]
        counts = [len(x) for x in lists]
        n = max(counts)
        if n == 0:
            continue
        lists = [x or [""] * n for x in lists]          # a fully blank column becomes blanks
        if any(len(x) != n for x in lists):
            detail = "; ".join(f"{c}={k}" for c, k in zip(columns, counts))
            if id_col is None:
                problems.append((work_id, "skipped", detail))
                continue
            problems.append((work_id, "kept IDs only", detail))
            n = len(lists[id_col])
            lists = [x if i == id_col else [""] * n for i, x in enumerate(lists)]
        for pos, values in enumerate(zip(*lists), start=1):
            if len(columns) == 1 or id_col is not None:
                if not any(v.strip() for v in values):  # drop empty slots (not for authors)
                    continue
            rows.append([work_id, pos, *values])
    return pd.DataFrame(rows, columns=["Work ID", "Position", *new_names]), problems


def label_to_bool(series):
    """'not is paratext' / "Isn't retracted" -> False; other labels -> True; blank stays blank."""
    result = (~series.str.contains(r"\bnot\b|n't", case=False, na=False)).astype("boolean")
    result[series.isna()] = pd.NA
    return result


def convert(input_path, output_dir=OUTPUT_DIR):
    start = time.time()
    output_dir.mkdir(parents=True, exist_ok=True)
    names = ["works", *SPLIT_TABLES]
    for name in names:
        (output_dir / f"{name}.csv").unlink(missing_ok=True)

    header = pd.read_csv(input_path, encoding="utf-8-sig", nrows=0).columns
    missing = [c for c in NEEDED_COLUMNS if c not in header]
    if missing:
        raise SystemExit(f"The export is missing these columns: {missing}")

    # dtype=str keeps IDs as written. Only an empty cell is blank: pandas would otherwise
    # read the country code "NA" (Namibia) as missing.
    chunks = pd.read_csv(input_path, encoding="utf-8-sig", dtype=str, chunksize=CHUNK_SIZE,
                         usecols=NEEDED_COLUMNS, keep_default_na=False, na_values=[""])
    seen, rows, log = set(), dict.fromkeys(names, 0), []
    for i, chunk in enumerate(chunks):
        chunk = chunk[~chunk["Work ID"].duplicated() & ~chunk["Work ID"].isin(seen)]
        seen.update(chunk["Work ID"])

        works = chunk[WORK_COLUMNS].copy()
        for col in ["Is paratext", "Retracted"]:
            works[col] = label_to_bool(works[col])
        tables = {"works": works}
        for name, (cols, new, id_col) in SPLIT_TABLES.items():
            tables[name], problems = explode(chunk, cols, new, id_col)
            log += [(name, *p) for p in problems]

        for name, table in tables.items():
            table.to_csv(output_dir / f"{name}.csv", mode="a" if i else "w", header=not i, index=False)
            rows[name] += len(table)
        print(f"  {len(seen):,} works read")

    log_path = output_dir / "misaligned_works.csv"
    if log:
        pd.DataFrame(log, columns=["Table", "Work ID", "Outcome", "Entries per column"]).to_csv(log_path, index=False)
    else:
        log_path.unlink(missing_ok=True)

    print(f"\nDone in {time.time() - start:.1f} s. Rows written:")
    for name in names:
        print(f"  {name}: {rows[name]:,}")
    for name in SPLIT_TABLES:
        n = sum(1 for entry in log if entry[0] == name)
        if n:
            print(f"  note: {n:,} works had misaligned columns in {name} (see {log_path.name})")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        found = sorted((BASE_DIR / "data").glob("works-*.csv"), key=lambda p: p.stat().st_mtime)
        if not found:
            raise SystemExit("No works-*.csv found in data/. Save your export there, or pass the file name.")
        path = found[-1]
    print(f"Reading {path.name} ({path.stat().st_size / 1e6:.1f} MB)")
    convert(path)