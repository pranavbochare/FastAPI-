import re
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import clock as service

client = TestClient(app)


def freeze(monkeypatch, *args):
    monkeypatch.setattr(service, "utc_now", lambda: datetime(*args, tzinfo=timezone.utc))


@pytest.mark.parametrize("path,fmt,pattern", [
    ("current", "24-hour", r"\d{2}:\d{2}:\d{2}"),
    ("timezone?tz=UTC", "24-hour", r"\d{2}:\d{2}:\d{2}"),
    ("format/12h", "12-hour", r"\d{2}:\d{2}:\d{2} (AM|PM)"),
    ("format/24h", "24-hour", r"\d{2}:\d{2}:\d{2}"),
])
def test_endpoints(path, fmt, pattern):
    r = client.get(f"/api/clock/{path}")
    assert r.status_code == 200
    assert r.json()["format"] == fmt
    assert re.fullmatch(pattern, r.json()["time"])
    assert r.headers["cache-control"] == "no-store"


@pytest.mark.parametrize("hour,expected", [(0, "12:00:00 AM"), (12, "12:00:00 PM"), (23, "11:00:00 PM")])
def test_12h_boundaries(monkeypatch, hour, expected):
    freeze(monkeypatch, 2026, 12, 22, hour, 0, 0)
    assert client.get("/api/clock/format/12h?tz=UTC").json()["time"] == expected


def test_date_rolls_over_across_timezones(monkeypatch):
    freeze(monkeypatch, 2026, 12, 31, 20, 0, 0)
    data = client.get("/api/clock/current").json()
    assert (data["date"], data["time"]) == ("2027-01-01", "01:30:00")


def test_daylight_saving(monkeypatch):
    freeze(monkeypatch, 2026, 7, 1, 12, 0, 0)
    assert client.get("/api/clock/timezone?tz=Europe/London").json()["time"] == "13:00:00"


@pytest.mark.parametrize("query,code", [
    ("", "MISSING_PARAMETER"), ("?tz=", "INVALID_TIMEZONE"), ("?tz=Mars/Base", "INVALID_TIMEZONE"),
    ("?tz=../../etc/passwd", "INVALID_TIMEZONE"), ("?tz=Asia", "INVALID_TIMEZONE"),
])
def test_timezone_errors(query, code):
    r = client.get(f"/api/clock/timezone{query}")
    assert r.status_code == 400
    assert r.json()["error"]["code"] == code


def test_frontend_is_served():
    assert "API Clock" in client.get("/").text
