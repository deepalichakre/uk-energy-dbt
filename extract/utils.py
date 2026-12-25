
from datetime import date, timedelta

import time

import requests

RETRY_STATUS = {429, 500, 502, 503, 504}

def get_with_retry(url: str, params: dict | None = None, attempts: int = 4) -> requests.Response:
    """GET a URL, retrying temporary failures with exponential backoff (2, 4, 8 seconds)."""
    for attempt in range(1, attempts + 1):
        try:
            r = requests.get(url, params=params, timeout=30)
            if r.status_code in RETRY_STATUS and attempt < attempts:
                wait_time = 2 ** attempt
                print(f"Retrying {url} in {wait_time} seconds...")
                time.sleep(wait_time)
                continue
            r.raise_for_status()   # any other 4xx/5xx raises straight away, with no retry
            return r
        except (requests.ConnectionError, requests.Timeout) as e:
            # TODO 2: if this was the last attempt, re-raise the error with `raise`.
            #         Otherwise print the error and the wait, then sleep 2 ** attempt seconds.
            if attempt == attempts:
                raise
            wait_time = 2 ** attempt
            print(f"Error occurred while fetching {url}: {e}")
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)
            
    r.raise_for_status()           # every attempt hit a retry status: fail with that error
    return r

def date_window(start: str | None, end: str | None) -> tuple[date, date]:
    """Use the dates given, or default to the rolling window: 3 days ago to tomorrow."""
    # if start is None, use date.today() - timedelta(days=3), else date.fromisoformat(start).
    #         Same for end, with date.today() + timedelta(days=1) as the default.
    if start is None:
        start_date = date.today() - timedelta(days=3)
    else:
        start_date = date.fromisoformat(start)

    if end is None:
        end_date = date.today() + timedelta(days=1)
    else:
        end_date = date.fromisoformat(end)

    return start_date, end_date