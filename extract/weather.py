"""Load hourly London weather from Open-Meteo into data/raw/weather/."""
import argparse
import json
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from utils import date_window
import requests

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
LATITUDE = 51.5072
LONGITUDE = -0.1276
HOURLY_VARS = "temperature_2m,wind_speed_10m,cloud_cover,shortwave_radiation"
OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "weather"


def fetch_day(day: date) -> tuple[dict, str]:
    """Return (the API's whole JSON response, which API was used) for one UTC day."""
    # pick the API. Before today -> ARCHIVE_URL and source_api = "archive";
    #         today or later -> FORECAST_URL and source_api = "forecast".
    if day < date.today():
        url = ARCHIVE_URL
        source_api = "archive"
    else:
        url = FORECAST_URL
        source_api = "forecast"

    #  build params: latitude, longitude, start_date and end_date (both day.isoformat()),
    #         hourly=HOURLY_VARS, timezone="UTC".
    params = {
        "latitude": LATITUDE,  
        "longitude": LONGITUDE,
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
        "hourly": HOURLY_VARS,
        "timezone": "UTC"
    }
    # one requests.get(url, params=params, timeout=30), raise_for_status(),
    #         time.sleep(0.2), then return (r.json(), source_api).
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    time.sleep(0.2)
    return r.json(), source_api



def save_day(day: date, response: dict, source_api: str) -> Path:
    """Write one file per day, overwriting any earlier file (idempotent)."""
    # row_count = number of entries in response["hourly"]["time"].
    #         Build {"day", "loaded_at_utc", "source_api", "row_count", "response"},
    #         write it to OUT_DIR / f"{day}.json" and return the path.
    row_count = len(response["hourly"]["time"])
    data = {
        "day": day.isoformat(),
        "loaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_api": source_api,
        "row_count": row_count,
        "response": response
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    file_path = OUT_DIR / f"{day}.json"
    with open(file_path, "w") as f:
        json.dump(data, f)
    return file_path

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", help="first UTC day, YYYY-MM-DD (default: 3 days ago)")
    parser.add_argument("--end", help="last UTC day, YYYY-MM-DD (default: tomorrow)")
    args = parser.parse_args()
    start_date, end_date = date_window(args.start, args.end)
    print(f"Fetching weather data from {start_date} to {end_date}...")
    # loop from start_date to end_date. For each day: fetch, and if row_count > 0
    #         save and print the day, row count and source_api; otherwise print that it was skipped.
    for day in (start_date + timedelta(days=i) for i in range((end_date - start_date).days + 1)):
        response, source_api = fetch_day(day)
        row_count = len(response["hourly"]["time"])
        print(f"Fetched {row_count} rows for {day} using {source_api} API.")
        if row_count > 0:
            path = save_day(day, response, source_api)
            print(f"Saved {row_count} rows for {day} to {path} using {source_api} API.")
        else:
            print(f"No data for {day}, skipping save.")

if __name__ == "__main__":
    main()