"""Load Octopus Agile half-hourly prices (London, region C) into data/raw/octopus/."""
import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

URL = ("https://api.octopus.energy/v1/products/AGILE-24-10-01/"
       "electricity-tariffs/E-1R-AGILE-24-10-01-C/standard-unit-rates/")
OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "octopus"

def fetch_day(day: date) -> list[dict]:
    """Return every price for one UTC day, following pagination."""
    # TODO 1: build period_from (day at 00:00Z) and period_to (next day at 00:00Z)
    period_from = datetime.combine(day, datetime.min.time(), tzinfo=timezone.utc)
    period_to = period_from + timedelta(days=1)

    # TODO 2: request the first page, then keep following data["next"] until it is None,
    #         adding each page's "results" to one list. Use timeout=30 and r.raise_for_status().
    rows = []
    params = {"period_from": period_from.isoformat(), "period_to": period_to.isoformat()}
    url_next = URL
    while True:
        r = requests.get(url_next, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        rows.extend(data["results"])
        if not data.get("next"):
            break
        url_next = data["next"]
        params=None  # Reset params for subsequent requests since 'next' already contains them

    return rows


def save_day(day: date, rows: list[dict]) -> Path:
    """Write one file per day, overwriting any earlier file (idempotent)."""
    # TODO 3: build {"day": ..., "loaded_at_utc": ..., "row_count": ..., "results": rows},
    #         write it to OUT_DIR / f"{day}.json" (create the folder if missing), return the path.
    data = {
        "day": day.isoformat(),
        "loaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "row_count": len(rows),
        "results": rows
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{day}.json"
    with open(path, "w") as f:
        json.dump(data, f)
    return path

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True, help="first UTC day, YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="last UTC day, YYYY-MM-DD (inclusive)")
    args = parser.parse_args()
    # TODO 4: loop from start to end. For each day, fetch, save, and print the day and
    #         row count. Skip saving if a day returns 0 rows (not published yet).
    start_date = datetime.strptime(args.start, "%Y-%m-%d").date()
    end_date = datetime.strptime(args.end, "%Y-%m-%d").date()
    current_date = start_date
    while current_date <= end_date:
        rows = fetch_day(current_date)
        if rows:
            path = save_day(current_date, rows)
            print(f"Saved {len(rows)} rows for {current_date} to {path}")
        else:
            print(f"No data for {current_date}, skipping save.")
        current_date += timedelta(days=1)

if __name__ == "__main__":
    main()       