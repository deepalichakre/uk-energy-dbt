
from datetime import date, timedelta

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