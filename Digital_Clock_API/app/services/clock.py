"""Business logic for time. The server reads its own clock in UTC and converts."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, available_timezones

from app.errors import APIError

DEFAULT_TIMEZONE = "Asia/Kolkata"
_FORMATS = {"24-hour": "%H:%M:%S", "12-hour": "%I:%M:%S %p"}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def get_time(tz_name: str, time_format: str = "24-hour") -> dict:
    # Checking against the known list also blocks path-like or odd input.
    if tz_name not in available_timezones():
        raise APIError("INVALID_TIMEZONE",
                       "Unknown timezone. Use an IANA name such as 'Asia/Kolkata'")
    local = utc_now().astimezone(ZoneInfo(tz_name))
    return {
        "success": True,
        "time": local.strftime(_FORMATS[time_format]),
        "date": local.strftime("%Y-%m-%d"),
        "timezone": tz_name,
        "format": time_format,
    }
