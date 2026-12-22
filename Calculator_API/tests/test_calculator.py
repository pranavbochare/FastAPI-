import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import calculator as service

client = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("path,body,expected", [
    ("add", {"num1": 20, "num2": 10}, 30),
    ("subtract", {"num1": 20, "num2": 10}, 10),
    ("multiply", {"num1": 20, "num2": 10}, 200),
    ("divide", {"num1": 20, "num2": 5}, 4),
    ("percentage", {"num1": 200, "num2": 10}, 20),
    ("power", {"num1": 2, "num2": 10}, 1024),
    ("modulus", {"num1": 20, "num2": 6}, 2),
    ("sqrt", {"num1": 16}, 4),
])
def test_success(path, body, expected):
    r = client.post(f"/api/calculator/{path}", json=body)
    assert r.status_code == 200
    assert r.json()["success"] is True
    assert r.json()["result"] == expected


@pytest.mark.parametrize("path,body,code", [
    ("divide", {"num1": 20, "num2": 0}, "DIVISION_BY_ZERO"),
    ("modulus", {"num1": 20, "num2": 0}, "DIVISION_BY_ZERO"),
    ("power", {"num1": 0, "num2": -1}, "DIVISION_BY_ZERO"),
    ("power", {"num1": 10, "num2": 1000}, "RESULT_OUT_OF_RANGE"),
    ("power", {"num1": -8, "num2": 0.5}, "INVALID_OPERATION"),
    ("multiply", {"num1": 1e308, "num2": 10}, "RESULT_OUT_OF_RANGE"),
    ("sqrt", {"num1": -1}, "NEGATIVE_SQUARE_ROOT"),
    ("add", {"num1": 1}, "MISSING_PARAMETER"),
    ("add", {"num1": "20", "num2": 1}, "INVALID_INPUT"),
    ("add", {"num1": True, "num2": 1}, "INVALID_INPUT"),
    ("add", {"num1": None, "num2": 1}, "INVALID_INPUT"),
    ("add", {"num1": 1, "num2": 1, "num3": 1}, "INVALID_INPUT"),
])
def test_client_errors(path, body, code):
    r = client.post(f"/api/calculator/{path}", json=body)
    assert r.status_code == 400
    assert r.json()["error"]["code"] == code


@pytest.mark.parametrize("raw", ['{"num1": NaN, "num2": 1}', '{"num1": Infinity, "num2": 1}',
                                 '{"num1": 1,', "", "[]"])
def test_bad_raw_bodies(raw):
    r = client.post("/api/calculator/add", content=raw,
                    headers={"Content-Type": "application/json"})
    assert r.status_code == 400
    assert r.json()["success"] is False


def test_unexpected_error_is_500_without_details(monkeypatch):
    def boom(a, b):
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(service, "add", boom)
    r = client.post("/api/calculator/add", json={"num1": 1, "num2": 2})
    assert r.status_code == 500
    assert r.json()["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert "secret" not in r.text
