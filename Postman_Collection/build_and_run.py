"""Single source of truth for the API test cases.

Usage (from the repository root, with both APIs running on ports 8000 and 8001):
    python Postman_Collection/build_and_run.py
It writes the Postman collection, then executes every case over real HTTP and
writes the reports in API_Test_Reports/.
"""
import csv
import json
import re
import time
import uuid
from datetime import datetime
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
BASE = {"calc": "http://127.0.0.1:8000", "clock": "http://127.0.0.1:8001"}
MAX_MS = 500
cases = []


def case(api, category, title, method, path, status, expect, body=None, raw=None, patterns=None):
    if body is not None:
        raw = json.dumps(body)
    n = sum(c["api"] == api for c in cases) + 1
    cases.append(dict(id=f"{'CALC' if api == 'calc' else 'CLK'}-{n:03d}", api=api,
                      category=category, title=title, method=method, path=path,
                      status=status, expect=expect, raw=raw, patterns=patterns or {}))


def ok(result):
    return {"success": True, "result": result}


def err(code):
    return {"success": False, "error": {"code": code}}


# ---------- Calculator ----------
# endpoint -> (valid body, expected result, boundary body, boundary status, boundary expectation)
CALC = {
    "add": ({"num1": 20, "num2": 10}, 30, {"num1": 1e308, "num2": 1e308}, 400, err("RESULT_OUT_OF_RANGE")),
    "subtract": ({"num1": 20, "num2": 10}, 10, {"num1": -1e308, "num2": 1e308}, 400, err("RESULT_OUT_OF_RANGE")),
    "multiply": ({"num1": 20, "num2": 10}, 200, {"num1": 1e308, "num2": 10}, 400, err("RESULT_OUT_OF_RANGE")),
    "divide": ({"num1": 20, "num2": 5}, 4, {"num1": 20, "num2": 0}, 400, err("DIVISION_BY_ZERO")),
    "percentage": ({"num1": 200, "num2": 10}, 20, {"num1": 200, "num2": 0}, 200, ok(0)),
    "power": ({"num1": 2, "num2": 10}, 1024, {"num1": 10, "num2": 1000}, 400, err("RESULT_OUT_OF_RANGE")),
    "modulus": ({"num1": 20, "num2": 6}, 2, {"num1": 20, "num2": 0}, 400, err("DIVISION_BY_ZERO")),
    "sqrt": ({"num1": 16}, 4, {"num1": 0}, 200, ok(0)),
}
for name, (valid, result, edge, edge_status, edge_expect) in CALC.items():
    p = f"/api/calculator/{name}"
    case("calc", "Valid request", f"{name}: valid input", "POST", p, 200, ok(result), valid)
    case("calc", "Missing parameter", f"{name}: num1 missing", "POST", p, 400, err("MISSING_PARAMETER"),
         {k: v for k, v in valid.items() if k != "num1"})
    case("calc", "Invalid data type", f"{name}: num1 is a string", "POST", p, 400, err("INVALID_INPUT"),
         {**valid, "num1": "abc"})
    case("calc", "Null value", f"{name}: num1 is null", "POST", p, 400, err("INVALID_INPUT"),
         {**valid, "num1": None})
    case("calc", "Empty value", f"{name}: num1 is empty string", "POST", p, 400, err("INVALID_INPUT"),
         {**valid, "num1": ""})
    case("calc", "Empty value", f"{name}: empty body", "POST", p, 400, {"success": False}, raw="")
    case("calc", "Boundary value", f"{name}: boundary input", "POST", p, edge_status, edge_expect, edge)
    case("calc", "Wrong method", f"{name}: GET not allowed", "GET", p, 405, err("METHOD_NOT_ALLOWED"))

add = "/api/calculator/add"
case("calc", "Error handling", "example 3: divide by zero with exact message", "POST", "/api/calculator/divide", 400,
     {"success": False, "error": {"code": "DIVISION_BY_ZERO", "message": "Division by zero is not allowed"}},
     {"num1": 20, "num2": 0})
case("calc", "Error handling", "sqrt of negative number", "POST", "/api/calculator/sqrt", 400,
     err("NEGATIVE_SQUARE_ROOT"), {"num1": -4})
case("calc", "Error handling", "fractional power of negative number", "POST", "/api/calculator/power", 400,
     err("INVALID_OPERATION"), {"num1": -8, "num2": 0.5})
case("calc", "Boundary value", "decimal inputs", "POST", add, 200, ok(4.0), {"num1": 1.5, "num2": 2.5})
case("calc", "Boundary value", "negative inputs", "POST", add, 200, ok(-30), {"num1": -20, "num2": -10})
case("calc", "Invalid data type", "boolean instead of number", "POST", add, 400, err("INVALID_INPUT"),
     {"num1": True, "num2": 1})
case("calc", "Invalid data type", "unknown extra field", "POST", add, 400, err("INVALID_INPUT"),
     {"num1": 1, "num2": 1, "x": 1})
case("calc", "Invalid data type", "NaN literal", "POST", add, 400, err("INVALID_INPUT"), raw='{"num1": NaN, "num2": 1}')
case("calc", "Invalid request", "malformed JSON", "POST", add, 400, err("MALFORMED_JSON"), raw='{"num1": 1,')
case("calc", "Incorrect endpoint", "unknown operation", "POST", "/api/calculator/cube", 404, err("NOT_FOUND"),
     {"num1": 2})

# ---------- Clock ----------
T24 = {"time": r"([01]\d|2[0-3]):[0-5]\d:[0-5]\d", "date": r"\d{4}-\d{2}-\d{2}"}
T12 = {"time": r"(0[1-9]|1[0-2]):[0-5]\d:[0-5]\d (AM|PM)", "date": r"\d{4}-\d{2}-\d{2}"}


def clock_ok(tz, fmt):
    return {"success": True, "timezone": tz, "format": fmt}


ENDPOINTS = [("current", "/api/clock/current", "24-hour", T24),
             ("timezone", "/api/clock/timezone", "24-hour", T24),
             ("12h", "/api/clock/format/12h", "12-hour", T12),
             ("24h", "/api/clock/format/24h", "24-hour", T24)]
for name, p, fmt, pat in ENDPOINTS:
    valid_path = p + "?tz=Europe/London" if name == "timezone" else p
    tz = "Europe/London" if name == "timezone" else "Asia/Kolkata"
    case("clock", "Valid request", f"{name}: valid request", "GET", valid_path, 200, clock_ok(tz, fmt), patterns=pat)
    case("clock", "Wrong method", f"{name}: POST not allowed", "POST", p, 405, err("METHOD_NOT_ALLOWED"))
    case("clock", "Incorrect endpoint", f"{name}: misspelled path", "GET", p + "x", 404, err("NOT_FOUND"))
    if name == "current":
        case("clock", "Boundary value", "current: unexpected query is ignored", "GET", p + "?tz=UTC", 200,
             clock_ok("Asia/Kolkata", fmt), patterns=pat)
        continue
    if name == "timezone":
        case("clock", "Missing parameter", "timezone: tz missing", "GET", p, 400, err("MISSING_PARAMETER"))
    else:
        case("clock", "Missing parameter", f"{name}: tz omitted uses default", "GET", p, 200,
             clock_ok("Asia/Kolkata", fmt), patterns=pat)
    case("clock", "Invalid data type", f"{name}: numeric tz", "GET", p + "?tz=12345", 400, err("INVALID_TIMEZONE"))
    case("clock", "Null value", f"{name}: tz=null", "GET", p + "?tz=null", 400, err("INVALID_TIMEZONE"))
    case("clock", "Empty value", f"{name}: empty tz", "GET", p + "?tz=", 400, err("INVALID_TIMEZONE"))
    case("clock", "Boundary value", f"{name}: 1000-character tz", "GET", p + "?tz=" + "a" * 1000, 400,
         err("INVALID_TIMEZONE"))
    case("clock", "Boundary value", f"{name}: UTC+14 zone", "GET", p + "?tz=Pacific/Kiritimati", 200,
         clock_ok("Pacific/Kiritimati", fmt), patterns=pat)


# ---------- Postman collection ----------
def postman_item(c):
    var = "{{calculator_url}}" if c["api"] == "calc" else "{{clock_url}}"
    path, _, query = c["path"].partition("?")
    url = {"raw": var + c["path"], "host": [var], "path": path.strip("/").split("/")}
    if query:
        key, _, value = query.partition("=")
        url["query"] = [{"key": key, "value": value}]
    req = {"method": c["method"], "header": [], "url": url}
    if c["raw"] is not None:
        req["header"] = [{"key": "Content-Type", "value": "application/json"}]
        req["body"] = {"mode": "raw", "raw": c["raw"], "options": {"raw": {"language": "json"}}}
    script = [
        f"const expected = {json.dumps(c['expect'])};",
        f"pm.test('status is {c['status']}', () => pm.response.to.have.status({c['status']}));",
        f"pm.test('responds within {MAX_MS} ms', () => pm.expect(pm.response.responseTime).to.be.below({MAX_MS}));",
        "const body = pm.response.json();",
        "pm.test('body matches expectation', () => {",
        "  for (const [k, v] of Object.entries(expected)) {",
        "    if (k === 'error') { for (const [ek, ev] of Object.entries(v)) pm.expect(body.error[ek]).to.eql(ev); }",
        "    else pm.expect(body[k]).to.eql(v);",
        "  }",
        "});",
        "if (!body.success) pm.test('error structure', () => {",
        "  pm.expect(body.error).to.have.all.keys('code', 'message');",
        "});",
    ]
    for key, pattern in c["patterns"].items():
        script.append(f"pm.test('{key} format', () => pm.expect(body.{key}).to.match(new RegExp({json.dumps('^(?:' + pattern + ')$')})));")
    return {"name": f"{c['id']} {c['title']}", "request": req,
            "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": script}}]}


collection = {
    "info": {"_postman_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "api-development")),
             "name": "API Development - Task 3.b",
             "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "variable": [{"key": "calculator_url", "value": BASE["calc"]}, {"key": "clock_url", "value": BASE["clock"]}],
    "item": [{"name": label, "item": [postman_item(c) for c in cases if c["api"] == api]}
             for api, label in (("calc", "Calculator API"), ("clock", "Digital Clock API"))],
}
(ROOT / "Postman_Collection/API_Development.postman_collection.json").write_text(json.dumps(collection, indent=2))


# ---------- Execute ----------
def matches(expected, actual):
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(k in actual and matches(v, actual[k]) for k, v in expected.items())
    return expected == actual


rows = []
with httpx.Client(timeout=5) as client:
    for c in cases:
        headers = {"Content-Type": "application/json"} if c["raw"] is not None else {}
        start = time.perf_counter()
        r = client.request(c["method"], BASE[c["api"]] + c["path"], content=c["raw"], headers=headers)
        ms = (time.perf_counter() - start) * 1000
        body = r.json()
        defects = []
        if r.status_code != c["status"]:
            defects.append(f"status {r.status_code}, expected {c['status']}")
        if not matches(c["expect"], body):
            defects.append("body does not match")
        if body.get("success") is False and set(body.get("error", {})) != {"code", "message"}:
            defects.append("wrong error structure")
        for key, pattern in c["patterns"].items():
            if not re.fullmatch(pattern, str(body.get(key, ""))):
                defects.append(f"bad {key} format")
        if ms > MAX_MS:
            defects.append(f"slow: {ms:.0f} ms")
        expected = {**c["expect"], **{k: f"matches {v}" for k, v in c["patterns"].items()}}
        rows.append({
            "API Test Case ID": c["id"], "Category": c["category"], "Description": c["title"],
            "Endpoint": c["path"] if len(c["path"]) < 80 else c["path"][:60] + "...(truncated)",
            "HTTP Method": c["method"], "Request Body": c["raw"] if c["raw"] is not None else "-",
            "Expected Response": json.dumps({"status": c["status"], "body": expected}),
            "Actual Response": json.dumps(body), "Status Code": r.status_code,
            "Response Time (ms)": round(ms, 1), "Pass / Fail": "Fail" if defects else "Pass",
            "Defect Details": "; ".join(defects) or "-",
        })

reports = ROOT / "API_Test_Reports"
for api, name in (("calc", "Calculator_API"), ("clock", "Digital_Clock_API")):
    mine = [r for r, c in zip(rows, cases) if c["api"] == api]
    with open(reports / f"{name}_Test_Report.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=mine[0].keys())
        w.writeheader()
        w.writerows(mine)
    passed = sum(r["Pass / Fail"] == "Pass" for r in mine)
    times = [r["Response Time (ms)"] for r in mine]
    md = [f"# {name.replace('_', ' ')} - Test Execution Report", "",
          f"- Executed: {datetime.now().astimezone():%Y-%m-%d %H:%M %Z}",
          "- Environment: local uvicorn server, HTTP client: httpx (`Postman_Collection/build_and_run.py`)",
          f"- Total: {len(mine)} | Passed: {passed} | Failed: {len(mine) - passed}",
          f"- Response time: average {sum(times) / len(times):.1f} ms, slowest {max(times):.1f} ms (limit {MAX_MS} ms, localhost)",
          ""]
    cols = list(mine[0].keys())
    md += ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in mine:
        md.append("| " + " | ".join(str(r[k]).replace("|", "\\|") for k in cols) + " |")
    (reports / f"{name}_Test_Report.md").write_text("\n".join(md) + "\n")
    print(name, f"{passed}/{len(mine)} passed, slowest {max(times)} ms")
for r in rows:
    if r["Pass / Fail"] == "Fail":
        print(r["API Test Case ID"], r["Defect Details"], r["Actual Response"][:200])
