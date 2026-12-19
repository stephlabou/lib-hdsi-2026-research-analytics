## Snapshot Extraction

Pulls raw OpenAlex records affiliated with UC San Diego and its
related organizations directly from OpenAlex's public S3 snapshot
(`s3://openalex/data/parquet/`) using DuckDB's `httpfs` extension. 

DuckDB is a database software that can interface with multiple 
different data formats.
### Setup

1. Install [uv](https://docs.astral.sh/uv/) if you don't have it.
2. Place the organizational identifiers spreadsheet at the **repo root**, named exactly:
   ```
   Bibliometrics - Organizational identifiers.xlsx
   ```
   `src/snapshot_extract/config.py` reads this file directly (`Sheet1`) and includes
   every organization that has a ROR and whose "Query inclusion" column is not `no`
   (a blank cell counts as included). To change which organizations are included,
   edit that sheet rather than the code.
3. Install dependencies:
   ```
   uv sync
   ```

### Running the extraction
The script fetches everything automatically and runs the extraction process on them 
locally.

```
uv run python -m snapshot_extract.extract --limit-files N
```

- Output lands in `data/raw/works/`, one gzipped JSON Lines file per source snapshot
  partition, preserving the raw OpenAlex record structure as-is.
- `--limit-files N` processes at most the first `N` snapshot files that are not
  already done, so re-running the same command keeps moving forward instead of
  re-selecting files that are already finished.
- `--row-limit N` caps reads from each snapshot file. You should generally use this 
when you want to run quit tests

### General Recommendations

- **Run in batches of 10 files max**: limit `N` to 10 at most. Start small and work 
  upwards, as larger batch sizes will increase the RAM usage (~1.2 GB per file).
