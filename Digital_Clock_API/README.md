# Digital Clock API

| Method | Endpoint | Query | Purpose |
|---|---|---|---|
| GET | /api/clock/current | - | Date and time in Asia/Kolkata |
| GET | /api/clock/timezone | tz (required) | Time in that zone |
| GET | /api/clock/format/12h | tz (optional) | 12-hour format |
| GET | /api/clock/format/24h | tz (optional) | 24-hour format |

Demo digital and analog clock: http://127.0.0.1:8001/

## Run
```bash
cd Digital_Clock_API
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```
Swagger UI: http://127.0.0.1:8001/docs (the page loads its assets from a CDN, so it needs internet). Raw schema: /openapi.json

## Unit tests
```bash
pip install -r requirements-dev.txt
pytest
```
