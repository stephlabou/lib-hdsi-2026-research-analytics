# Pulling UCSD works from OpenAlex with the web interface (OQL)

## What does this approach do?

This approach uses the OpenAlex website to find every work from UC San Diego for a range of years, downloads the result as a CSV file, and converts that file into tidy tables ready for analysis. No programming is needed for the first two steps.

**Overview of steps**

1. [Build the query](#1-the-query) for the years you're interested in
2. [Run it and export](#2-how-to-run-and-export) from openalex.org
3. [Convert the export](#3-convert-the-export-to-tables) to tables
4. Check [known limitations and troubleshooting](#known-limitations-and-troubleshooting) if something goes wrong
5. (Optional) See a [worked example](#example-search)

## Key terms

| Term | What it means |
| --- | --- |
| OpenAlex | A free, open index of scholarly research: papers, datasets, authors, institutions and more. |
| OQL | OpenAlex Query Language. The search language you type into the OQL tab on openalex.org. |
| Work | One research output in OpenAlex, such as an article, dataset, preprint or book chapter. |
| Work ID | OpenAlex's unique code for a work (for example `W2741809807`). Every table in this approach uses it to link rows. |
| Organization ID | OpenAlex's unique code for an institution (for example `I36258959` for UC San Diego). Used inside the query. |
| ROR ID | Research Organization Registry ID. A standard web address that identifies an institution (for example `https://ror.org/0168r3w48`). It appears in the export. |
| ORCID | A unique ID for a researcher, so people with the same name can be told apart, but not every author has one. |
| DOI | Digital Object Identifier. A permanent web link for a work, for example `https://doi.org/10.1000/xyz`. |
| Paratext | Material that is not research itself, such as covers, tables of contents and front matter. OpenAlex flags these. |
| Export | The CSV file you download from OpenAlex after running a query. |

**What is in this folder**

| File | What it is |
| --- | --- |
| `README.md` | These instructions |
| `requirements.txt` | The Python package the converter needs |
| `make_oql_query.py` | Prints the query for the years you choose |
| `convert_export.py` | Converts the exported CSV into tables |
| `example_search.ipynb` | Worked example: query results, what a raw export looks like, why the converter is needed |
| `examples/sample_export.csv` | A tiny made-up export (so you can see the file structure) used by the example |

## Before you start (one-time setup)

Building the query and exporting from the website don't need any setup. Only the conversion step (step 3) and the example notebook need Python. 

**Getting the files:** On the GitHub page, click the green **Code** button, then **Download ZIP**, and unzip it. Open the `oql-web` folder.

**Opening a terminal:** This is where you type the commands in this guide.
- **Mac:** right-click the `oql-web` folder and choose **New Terminal at Folder**.
- **Windows:** open the folder, click the address bar, type `cmd`, and press Enter.

For step 3, you need Python 3.9 or newer. To check, open a terminal and run `python3 --version`. If you don't have it, you can download it from https://www.python.org/downloads/.

#### Setup Steps: 

1. Open a terminal in this folder.
2. Create a private Python environment and switch it on:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   (On Windows, type `python` instead of `python3` in every command in this guide. Additionally, the second line is `.venv\Scripts\activate` on Windows.)
   Your prompt now starts with `(.venv)`.
3. Install the package the converter needs:
   ```
   pip install -r requirements.txt
   ```

Each time you come back, run the `source .venv/bin/activate` line again before using the scripts.

To read `example_search.ipynb`, you can simply open it on GitHub, where it displays without any installing needed. To run it yourself, also install Jupyter with `pip install jupyter`.

## 1. The query

The query asks OpenAlex for all works from a range of years that are linked to any of four UC San Diego organizations:

| Organization | OpenAlex ID | ROR ID |
| --- | --- | --- |
| University of California San Diego | I36258959 | https://ror.org/0168r3w48 |
| San Diego Supercomputer Center | I181653535 | https://ror.org/04mg3nk07 |
| Scripps Institution of Oceanography | I150209017 | https://ror.org/04v7hvq31 |
| University of California San Diego Medical Center | I4210132395 | https://ror.org/03aw5sn18 |

The query itself uses the OpenAlex IDs. The ROR IDs are listed because they appear in the export (the `ROR ID` column) and do not change over time.

The query for 2020 to 2026:

```
get works from 2020–2026 from [University of California San Diego](I36258959) or [San Diego Supercomputer Center](I181653535) or [Scripps Institution of Oceanography](I150209017) or [University of California San Diego Medical Center](I4210132395)
```

### Reading the query in plain English

- `get works` means: give me the list of works.
- `from 2020–2026` means: published in any year from 2020 through 2026.
- `from [University of California San Diego](I36258959) or [...]` means: linked to at least one of these four organizations. The name in square brackets is a label, and the code in parentheses is the organization ID that OpenAlex actually uses.
- `or` between the organizations means a work only needs to match **one** of them to be included.

So the whole query reads: *works published 2020–2026 that are linked to any of the four UC San Diego organizations.*

### Changing the years

Only the years change. In the query above it is the part right after `get works from`:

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

Here `2022` is the first year and `2025` is the last year. The script prints the full query for those years. Copy the printed line into the OQL box. If you run it without years (`python3 make_oql_query.py`), it asks you for them. This script needs no setup beyond Python itself.

To get counts instead of a list of works, add `year` or `type` at the end. For example, `python3 make_oql_query.py 2022 2025 type` prints a query that counts works of each type.

OQL documentation: https://help.openalex.org/access/oql/

## 2. How to run and export

1. Go to https://openalex.org and open the **OQL** tab at the top of the search page.
2. Paste the query and run it. The number of works found appears with the results.
3. Click the **export** button (a download icon). A dialog shows the number of rows and an estimated cost. (Note that you need to be signed in to OpenAlex (a free account) to export.)
4. In the dialog choose:
   - **Format:** CSV
   - **Include abstracts:** off (turning it on makes the file much larger)
   - **Columns:** select all columns. (The converter only reads the 24 it needs and ignores the rest.)
5. Start the export and save the file in a folder named `data/` next to the scripts. Create the folder if it does not exist.

Things to know:
- Exports use a small budget (the estimated cost is shown in the dialog), so avoid exporting more often than needed.
- The export cannot be combined with `sample`. If you want a small test file, use a narrow query, for example one organization and one year.
- A full export (about 130,000 works) is a large file, roughly 700 MB.
- Counts change over time because OpenAlex is updated continuously. Note the date you ran the query.

## 3. Convert the export to tables

The exported CSV has one row per work, but authors, countries, institutions and funders are packed into single cells separated by `|`. `convert_export.py` splits them into separate tables. This step needs the setup above.

There are several tables instead of one big one because a work can have many authors, countries and funders that do not line up with each other. Keeping them in separate tables, linked by `Work ID`, avoids repeating information and avoids creating connections that are not in the data.

1. Make sure the exported CSV is in the `data/` folder (its name starts with `works-`).
2. With your environment switched on, run from this folder:
   ```
   python3 convert_export.py
   ```
   It uses the newest `works-*.csv` in `data/`. To name a file yourself, add its path: `python3 convert_export.py data/yourfile.csv` (here `data/yourfile.csv` is the location of your export).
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

The converted tables total about 385 MB.

The script also saves a file called `misaligned_works.csv`. It lists works where the author names and author IDs didn't match up (for example, 3 names but only 2 IDs), so the script left them out instead of guessing. See "Known limitations" below. `example_search.ipynb` shows a small example of this, and why the script is needed.

## Known limitations and troubleshooting

### Known limitations

- **Citations:** sum citations from the `works` table only. Summing after joining to `work_authors` counts each work once per author.
- **Countries and ROR IDs** cannot be linked to individual authors, so they have their own tables.
- **Institutions** are listed once per work, not per author, so authors cannot be matched to institutions.
- **Some works are left out of `work_authors`:** works whose author names and author IDs have different numbers of entries (about 0.4% in the full export) are skipped and listed in `misaligned_works.csv`.
- **No publisher column:** the export has only the journal (`Source`).
- **Counts change:** OpenAlex is updated continuously, so the same query gives different totals on different days.
- **Some tables are too big for Excel.** Excel shows only the first 1,048,576 rows of a file. `work_authors` and `work_countries` have more rows than that for a full export, so open them with Python (for example, in a notebook) and not Excel.

### Troubleshooting

| Problem | What to do |
| --- | --- |
| `ModuleNotFoundError: No module named 'pandas'` | The setup was skipped or the environment is switched off. Run `source .venv/bin/activate`, then `pip install -r requirements.txt`. |
| `No works-*.csv found in data/` | The export is not in the right place. Run the script from this folder, and save the export in a `data/` folder next to `convert_export.py`. Or give the file path: `python3 convert_export.py path/to/file.csv`. |
| The export has 0 works, or the OQL tab shows an error | Copy the query from the script or this README again. The years must be joined by a long dash (`–`), not a hyphen, and the start year must not be after the end year. |
| `The export is missing these columns` | The export was made with too few columns. Export again with all columns selected (step 2). |
| The export button shows a cost you cannot afford | The export budget is limited. Use a narrower query (one organization, fewer years) or wait a day for the daily budget to reset. |
| The converter runs out of memory | Open `convert_export.py` and lower `CHUNK_SIZE` (for example from `10_000` to `2_000`). |
| The example notebook cannot find `convert_export` or the sample file | Open the notebook from this folder so it can see the scripts and the `examples/` folder. Or, just read the example notebook from GitHub, since it's not necessary to run to walk through the example. |

## Example search

The worked example, kept separate from these instructions, is in **`example_search.ipynb`**. It contains:

- the 2020–2026 query and the results it returned (works per year and per type, and each organization alone)
- a tiny sample of a raw export, showing the packed `|` cells and the problems the converter handles
- the converter run on that sample

Headline results from the full run: the 2020–2026 query returned 135,577 works on 2026-11-03 and 131,927 on 2026-11-16. The UCSD ID alone returns the same works as all four organizations combined.
