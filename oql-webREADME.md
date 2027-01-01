# Pulling UCSD works from OpenAlex with the web interface (OQL)

## What does this approach do?

This approach uses the OpenAlex website to find every work from UC San Diego for a range of years, downloads the result as a CSV file, and converts that file into tidy tables ready for analysis. No programming is needed for the first two steps.

**Overview of steps**

1. [Build the query](#1-the-query) for your years
2. [Run it and export](#2-how-to-run-and-export) from openalex.org
3. [Convert the export](#3-convert-the-export-to-tables) to tables
4. (Optional) See a [worked example](#example-search)

**What is in this folder**

| File | What it is |
| --- | --- |
| `README.md` | These instructions |
| `make_oql_query.py` | Prints the query for the years you choose |
| `convert_export.py` | Converts the exported CSV into tables |
| `example_search.ipynb` | Worked example: query results, what a raw export looks like, why the converter is needed |
| `examples/sample_export.csv` | A tiny made-up export (so you can see the file structure) used by the example |
| `step3_exploratory_analysis.ipynb` | Example analysis that reads the converted tables |

## 1. The query

The query asks OpenAlex for all works from a range of years that are linked to any of four UC San Diego organizations:

| Organization | OpenAlex ID |
| --- | --- |
| University of California San Diego | I36258959 |
| San Diego Supercomputer Center | I181653535 |
| Scripps Institution of Oceanography | I150209017 |
| University of California San Diego Medical Center | I4210132395 |

The query for 2020 to 2026:

```
get works from 2020–2026 from [University of California San Diego](I36258959) or [San Diego Supercomputer Center](I181653535) or [Scripps Institution of Oceanography](I150209017) or [University of California San Diego Medical Center](I4210132395)
```

### Changing the years

Only the **first year range** changes. In the query above it is the part right after `get works from`:

```
get works from 2020–2026 from [University ...
                ^^^^ ^^^^
              start  end
```

- Replace `2020` with your first year and `2026` with your last year. Keep the dash between them (it is a long dash, `–`, so copy it from the query rather than typing a hyphen).
- For a single year, write just that year: `get works from 2024 from [University ...`
- Leave everything after the second `from` as it is.

**Easier: let the script write the query.** From this folder run:

```
python3 make_oql_query.py 2022 2025
```

It prints the full query for those years. Copy the printed line into the OQL box. Run it without years (`python3 make_oql_query.py`) and it asks for them. It only uses the Python standard library.

OQL documentation: https://help.openalex.org/access/oql/

## 2. How to run and export

1. Go to https://openalex.org and open the **OQL** tab at the top of the search page.
2. Paste the query and run it. The number of works found appears with the results.
3. Click the **export** button (a download icon). A dialog shows the number of rows and an estimated cost.
4. In the dialog choose:
   - **Format:** CSV
   - **Include abstracts:** off (turning it on makes the file much larger)
   - **Columns:** select all columns. (The converter only reads the 24 it needs and ignores the rest.)
5. Start the export and save the file in a folder named `data/` next to the scripts. Create the folder if it does not exist. `data/` is listed in `.gitignore`, so the file is never uploaded to GitHub.

Things to know:
- Exports use a small budget (the estimated cost is shown in the dialog), so avoid exporting more often than needed.
- The export cannot be combined with `sample`. If you want a small test file, use a narrow query, for example one organization and one year.
- A full export (about 130,000 works) is a large file, roughly 700 MB.
- Counts change over time because OpenAlex is updated continuously. Note the date you ran the query.

## 3. Convert the export to tables

The exported CSV has one row per work, but authors, countries, institutions and funders are packed into single cells separated by `|`. `convert_export.py` splits them into separate tables. Requires Python 3 with pandas.

1. Make sure the exported CSV is in the `data/` folder (its name starts with `works-`).
2. From the folder containing the script, run:
   ```
   python3 convert_export.py
   ```
   It uses the newest `works-*.csv` in `data/`. To name a file yourself: `python3 convert_export.py data/yourfile.csv`
3. The tables are written to `data/tables/`. Running it again overwrites them. A full export takes about 10 seconds.

**Tables** (all share the `Work ID` column so they can be joined):

| Table | One row per | Columns |
| --- | --- | --- |
| `works` | work | Work ID, DOI, Title, Year, Type, Citation count, Open access, Open Access status, Source, Source IDs, Domain, Field, Topic, Is paratext, Retracted |
| `work_authors` | author per work | Work ID, Position, Author, Author ID, ORCID |
| `work_countries` | country entry per work | Work ID, Position, Country |
| `work_institutions` | institution per work | Work ID, Position, Institution, Institution ID |
| `work_funders` | funder per work | Work ID, Position, Funder, Funder ID |
| `work_rors` | ROR ID entry per work | Work ID, Position, ROR ID |

The script also writes `misaligned_works.csv`, listing works whose columns could not be matched up (see below).

**Using the tables**
- Sum citations from the `works` table only. Summing after joining to `work_authors` counts each work once per author.
- Countries and ROR IDs cannot be linked to individual authors, so they have their own tables.
- Institutions are listed once per work, not per author, so authors cannot be matched to institutions.
- Works whose author names and author IDs have different numbers of entries are left out of `work_authors` (about 0.4% in the full export) and are listed in `misaligned_works.csv`.
- There is no publisher column, only the journal (`Source`).

Why the script does what it does, with before and after examples, is shown in `example_search.ipynb`.

## Data and privacy

The full export and converted tables stay on your computer in `data/` and are not stored in this repo. Large files and API keys should never be committed.

## Example search

The worked example, kept separate from these instructions, is in **`example_search.ipynb`**. It contains:

- the 2020–2026 query and the results it returned (works per year and per type, and each organization alone)
- a tiny sample of a raw export, showing the packed `|` cells and the problems the converter handles
- the converter run on that sample

Headline results from the full run: the 2020–2026 query returned 135,577 works on 2026-11-03 and 131,927 on 2026-11-16. The UCSD ID alone returns the same works as all four organizations combined. An example analysis built on the converted tables is in `step3_exploratory_analysis.ipynb`.