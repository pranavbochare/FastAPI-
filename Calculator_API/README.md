# Calculator API

All endpoints are `POST`, JSON in and JSON out.

| Endpoint | Body | Result |
|---|---|---|
| /api/calculator/add | num1, num2 | num1 + num2 |
| /api/calculator/subtract | num1, num2 | num1 - num2 |
| /api/calculator/multiply | num1, num2 | num1 x num2 |
| /api/calculator/divide | num1, num2 | num1 / num2 |
| /api/calculator/percentage | num1, num2 | num2 % of num1 |
| /api/calculator/power | num1, num2 | num1 ^ num2 |
| /api/calculator/modulus | num1, num2 | num1 mod num2 |
| /api/calculator/sqrt | num1 | square root of num1 |

```bash
curl -X POST http://127.0.0.1:8000/api/calculator/add -H "Content-Type: application/json" -d '{"num1":20,"num2":10}'
```

## Run
```bash
cd Calculator_API
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Swagger UI: http://127.0.0.1:8000/docs (the page loads its assets from a CDN, so it needs internet). Raw schema: /openapi.json

## Unit tests
```bash
pip install -r requirements-dev.txt
pytest
```
