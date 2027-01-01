"""
Print the OQL query for UC San Diego works in a range of years.

Run it, then copy the printed line into the OQL tab on openalex.org:
    python3 make_oql_query.py 2020 2026      # years given on the command line
    python3 make_oql_query.py                # or it asks you for the years

To add a group-by count (works per year, per type), add "year" or "type":
    python3 make_oql_query.py 2020 2026 type
"""

import sys

# The four UC San Diego organizations in OpenAlex (name, ID)
ORGANIZATIONS = [
    ("University of California San Diego", "I36258959"),
    ("San Diego Supercomputer Center", "I181653535"),
    ("Scripps Institution of Oceanography", "I150209017"),
    ("University of California San Diego Medical Center", "I4210132395"),
]


def build_query(start_year, end_year, group_by=None):
    if start_year > end_year:
        raise ValueError("The start year must not be after the end year.")
    orgs = " or ".join(f"[{name}]({oa_id})" for name, oa_id in ORGANIZATIONS)
    years = f"{start_year}–{end_year}" if start_year != end_year else str(start_year)  # en dash
    if group_by:
        return f"get the count of works from {years} from {orgs} by {group_by}"
    return f"get works from {years} from {orgs}"


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 2:
        args = [input("Start year (e.g. 2020): "), input("End year (e.g. 2026): ")] + args[2:]
    try:
        start, end = int(args[0]), int(args[1])
        print("\n" + build_query(start, end, args[2] if len(args) > 2 else None))
    except ValueError as error:
        sys.exit(f"Please give two whole-number years. ({error})")