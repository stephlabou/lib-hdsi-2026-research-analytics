# Pull UC San Diego research data from OpenAlex with the command line (CLI approach)

This folder contains a set of scripts that download information about UC San Diego (UCSD) research publications from [OpenAlex](https://openalex.org), organize it into spreadsheets, and produce summary statistics and charts.

This is one of four approaches the project tested for getting the same data out of OpenAlex. See the main project README for how the four approaches compare.

## Who this is for

You work in a library, you know what OpenAlex is, and you want to run or review this workflow. You do not need to know how to write code. You do need to be comfortable typing commands into a terminal and following numbered steps.

## Current status

**The full download has not finished.** The last run stopped when the computer's disk filled up, after downloading about 46% of the publications. Because of this, we have not yet run the analysis on the complete data, and there are no final results to report.

| What | Status |
| --- | --- |
| Counting matching publications | Done: 131,290 (run on 2026-11-04) |
| Downloading all publications | Stopped at 60,536 of 131,290 |
| Converting downloads to spreadsheets | Tested on sample data only |
| Summary statistics and charts | Tested on sample data only |

To finish, the download needs more storage space. See [Storage](#storage-this-approach-needs-a-lot-of-disk-space).

## Key terms

| Term | Meaning |
| --- | --- |
| **OpenAlex** | A free, open catalog of scholarly publications, authors, institutions, and funders. |
| **Work** | OpenAlex's word for one publication, such as a journal article, book, or dataset. |
| **CLI (command line interface)** | A tool you run by typing commands into a terminal window instead of clicking buttons. |
| **ROR ID** | A unique identifier for a research organization, from the [Research Organization Registry](https://ror.org). We use ROR IDs to tell OpenAlex which organizations to look for. |
| **API key** | A free personal password that OpenAlex requires before it lets you download data. |
| **JSON file** | A text file that stores structured data. The CLI saves one JSON file per work. |
| **CSV file** | A simple spreadsheet file that opens in Excel or Google Sheets. |

## What this workflow does

The workflow has three steps. Each step is one script that you run.

| Step | Script | What it does | What you get |
| --- | --- | --- | --- |
| 0 | `config.py` | Holds the settings: which organizations, which years, and where to save files. This is the only file you should need to edit. | Nothing to run. |
| 1 | `01_download.py` | Downloads the complete record for every matching publication. | One JSON file per publication in `data/full/raw_json/` |
| 2 | `02_flatten.py` | Converts the JSON files into spreadsheets. | CSV files in `data/full/tables/` |
| 3 | `03_analysis.py` | Calculates summary statistics and draws charts. | Text, CSV, and PNG files in `data/full/figures/` |

The folder `tests/` contains `make_sample_data.py`. It creates 400 fake publications so you can try steps 2 and 3 without downloading anything.

## What is included in the search

**Date of the search:** 2026-11-04

**Years:** 2020 through 2026. Note that 2026 is a partial year.

**Organizations:** A publication is included if at least one of its authors is affiliated with any of these four organizations.

| Organization | ROR ID |
| --- | --- |
| University of California San Diego | 0168r3w48 |
| San Diego Supercomputer Center | 04mg3nk07 |
| Scripps Institution of Oceanography | 04v7hvq31 |
| University of California San Diego Medical Center | 03aw5sn18 |

These organizations come from the project's organizational identifiers spreadsheet. The search matches only these four exactly. It does not automatically include other related organizations, such as UC San Diego Health System, unless they are on the spreadsheet's "yes" list and added to `config.py`.

<details>
<summary>The exact search filter (for technical reviewers)</summary>

`01_download.py` builds this filter. The `|` symbol means "or".

```
authorships.institutions.ror:https://ror.org/0168r3w48|https://ror.org/04mg3nk07|https://ror.org/04v7hvq31|https://ror.org/03aw5sn18,publication_year:2020-2026
```

</details>

## Before you start

You need:

- A computer with Python installed.
- At least **15 GB of free disk space** for the full download. The complete download is estimated at about 9 GB, and the extra room covers the spreadsheets and temporary files.
- A free OpenAlex API key.
- A stable internet connection. The full download takes at least 30 minutes.

## Set up

1. Install the required tools. In your terminal, run:

   ```
   pip install openalex-official pandas matplotlib networkx
   ```

2. Get a free API key. Create an account at [openalex.org](https://openalex.org) and copy your key from your account settings.

3. Save your key so the scripts can use it.

   - Mac or Linux:
     ```
     export OPENALEX_API_KEY="your-key"
     ```
   - Windows PowerShell:
     ```
     $env:OPENALEX_API_KEY="your-key"
     ```

4. Check that your key works and see how many credits you have left:

   ```
   openalex status --api-key $OPENALEX_API_KEY
   ```

5. (Optional) To change the organizations or years, open `config.py`. To leave an organization out, delete its line.

## Run the workflow

Run these commands in order from this folder.

1. **Count how many publications match.** This is one quick request and downloads nothing.

   ```
   python 01_download.py --count-only
   ```

   Expected result: a number close to 131,290. The exact number changes as OpenAlex updates its data.

2. **Run a small test.** This downloads one week of data into a separate `data/test/` folder, so you can confirm everything works.

   ```
   OPENALEX_RUN=test python 01_download.py --test
   ```

3. **Run the full download.**

   ```
   python 01_download.py
   ```

   If the download stops for any reason, run the same command again. It resumes where it left off.

4. **Convert the downloads to spreadsheets.**

   ```
   python 02_flatten.py
   ```

5. **Create the statistics and charts.**

   ```
   python 03_analysis.py
   ```

Each script prints a report on the size of its output when it finishes.

**Tip:** Add `--dry-run` to the download command to see the command it would run without running it.

## What you will get

When the full run finishes, these files will appear in `data/full/`.

**Spreadsheets** (in `tables/`)

| File | Contents |
| --- | --- |
| `works.csv` | One row per publication |
| `authorships.csv` | One row per author on each publication |
| `topics.csv` | The subjects assigned to each publication |
| `funders.csv` | The funders listed for each publication |
| `citations_by_year.csv` | How many citations each publication received in each year |

**Summary results** (in `figures/`)

| File | Contents |
| --- | --- |
| `summary.txt` | Total publications for 2020-2026 and for the last five years (2022-2026), plus the number of unique UCSD authors |
| `top_publishers_journals.csv` | The 10 publishers with the most publications, and each one's top 5 journals |
| `top_funders_topics.csv` | The 10 most frequent funders, and each one's top 5 topic areas |
| `fig_formats_by_year.png` | Chart of publication types by year |
| `fig_open_access.png` | Chart of open access status |
| `fig_collab_countries.png` | Chart of collaborating countries |
| `fig_collab_network.png` | Network diagram of collaborations |

## Storage: this approach needs a lot of disk space

The CLI saves one file for every publication. A full run creates about 131,000 files.

- Each file holds the complete record, so the average file is about 66 KB.
- The full download is estimated at about **8.9 GB**. This is a calculation (131,290 publications x 66 KB), not a measurement.
- Many small files take up more disk space than their combined size suggests. They are also slow to copy, zip, or share.

**What happened in our run:** The download ran for about 17-18 minutes, saved 60,536 files (about 3.8 GB), and then stopped with the error `[Errno 28] No space left on device`. The log file `openalex-download.log` records this error. The log also shows several temporary OpenAlex server errors ("504 Gateway Timeout"). Those did not stop the download, because the CLI recovered and resumed.

**Ways to reduce the storage you need.** We have not built these into the scripts yet.

- Download one year at a time. Convert it to CSV, then delete that year's JSON files.
- Save the files to an external drive by using the `--output` option, or run the workflow on a cloud computer. The CLI also supports saving to Amazon S3.
- After the CSV files exist, compress or delete the raw JSON files.

## Troubleshooting

| What you see | What it means | What to do |
| --- | --- | --- |
| `No space left on device` (error 28) | Your disk is full. | Free up space or save to another drive. Then run the download command again to resume. |
| `504 Gateway Timeout` or connection timeout | OpenAlex's servers were busy. | Wait. The CLI retries on its own. If it stops, run the same command again. |
| An error about your API key | The key is missing or wrong. | Repeat set up steps 3 and 4. |
| `--count-only` gives a different number than before | OpenAlex updates its data continuously. | This is normal. Record the date of each run. |

## Known limitations

### About the CLI tool

These come from the [OpenAlex CLI documentation](https://help.openalex.org/access/cli/) and the tool's PyPI page (version 0.3.x, November 2026). Run `openalex --help` to check whether they have changed.

- **It works with publications only.** There is no command for authors, institutions, or funders yet. Matching library faculty and staff to OpenAlex author IDs needs a separate script that uses the OpenAlex API.
- **It cannot create CSV files.** This is why `02_flatten.py` exists.
- **It requires an API key,** even to download metadata.
- **It is a work in progress.** Options may change.
- **It adds extra files** to the output folder (`openalex-download.log` and a checkpoint file). The scripts ignore them.

### About the data

- **Long author lists are cut off.** OpenAlex keeps only the first 100 authors for each publication. Publications with more authors undercount UCSD researchers. Step 3 reports how many publications are affected.
- **Funder information is incomplete.** Many publications list no funder.
- **Author IDs are not people.** OpenAlex builds author profiles automatically. One person can have several IDs, and two different people can share one.
- **2026 is a partial year,** and counts change whenever OpenAlex updates its data.
- **The CLI count is lower than the web count.** The OpenAlex Query Language (OQL) web interface returned about 135,600 publications on 2026-11-03. The CLI count one day later was 131,290, about 3% lower. We have not found the cause yet. Possible reasons: the one-day gap, or the web interface selecting by institution ID while the CLI filter uses ROR IDs.

## How the CLI compares to the other approaches

| | Web / OQL | API | CLI (this approach) | Snapshot |
| --- | --- | --- | --- | --- |
| Effort | Point and click | You write your own code to page through results | One command | Large download, and you filter it yourself |
| Output | Browser export | JSON that you collect yourself | One JSON file per publication | The whole OpenAlex database |
| Handles paging, retries, and resuming | Yes, the browser does | No, you write it | Yes, built in | Not applicable |
| Record types | Several | All | Publications only (currently) | All |
| Repeatable by script | No, manual steps | Yes | Yes | Yes |
| Needs local storage | No | Yes | Yes (the heaviest part) | Yes |

## How the analysis defines its terms

These definitions are our current choices. Please confirm or change them.

| Term | Definition used |
| --- | --- |
| Last 5 years | 2022-2026, reported alongside the full 2020-2026 total |
| Journal article | A work of type `article` published in a source of type `journal` |
| Books | Works of type `book` or `book-chapter` |
| UCSD researcher | A distinct OpenAlex author ID on an authorship at one of the four organizations |
| Citation metric | Total lifetime citations of journal articles, grouped by publication year, divided by the number of unique UCSD authors on those articles. An alternative is citations received in each year (see `citations_by_year.csv`). |
| Funder topic areas | The 26 OpenAlex "fields" (OpenAlex has only 4 broader domains). You can change this with `FUNDER_TOPIC_LEVEL` in `config.py`. |
| Collaboration charts | The United States is left out by default. You can change this with `INCLUDE_US_IN_COLLAB_CHART` in `config.py`. |

## Testing status

- `--count-only` ran successfully against the live OpenAlex service.
- A test run completed all three steps (download, flatten, analysis).
- The full download stopped at 60,536 files because the disk filled up. Steps 2 and 3 have not been run on the full data.

We do not recommend running steps 2 and 3 on a partial download, because the totals would be misleading.
