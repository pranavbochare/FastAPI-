# API Architecture

## Diagram
```mermaid
flowchart LR
    subgraph Client
        UI[Frontend / Postman]
    end
    subgraph Server[FastAPI application on Uvicorn]
        MW[Logging middleware] --> R[Router / endpoint]
        R --> V[Validation - Pydantic]
        V --> C[Controller]
        C --> S[Service layer - business logic]
        EH[Error handlers]
    end
    DB[(Database - not used in these APIs)]
    UI -- "HTTP(S) request: method, headers, params, JSON body" --> MW
    S -.-> DB
    C -- "JSON response + status" --> UI
    V -- invalid --> EH
    S -- rule broken --> EH
    EH -- "error JSON + status" --> UI
```

Authentication and authorization would sit between the router and the controller. They are not implemented because nothing here is private.

## Components
| Component | Responsibility | Where in this repository |
|---|---|---|
| Client / frontend | Sends requests, shows results | Postman; `Digital_Clock_API/app/static/index.html` |
| API endpoint | Method + path | `app/routers/` |
| HTTP methods | Intent of the request | POST (calculator), GET (clock) |
| Request headers | Metadata, e.g. `Content-Type`, `Authorization` | `Content-Type: application/json` |
| Request parameters | Values in the URL | `?tz=Europe/London` |
| Request body | Data sent with POST/PUT/PATCH | `{"num1": 20, "num2": 10}` |
| Backend controller | Translates HTTP to function calls | `app/routers/` |
| Service layer | Business rules, no HTTP knowledge | `app/services/` |
| Database layer | Stores and reads data | None (stateless APIs) |
| API response | Status, headers, JSON | `app/schemas.py` |
| Authentication / authorization | Identity and permissions | Not implemented |
| Error handling | One error shape; no internal details leaked | `app/errors.py` |
| Logging | Method, path, status, duration; tracebacks for 500 | `app/middleware.py`, `app/errors.py` |

## Design decisions
1. **Layers** (router, service) so the logic can be tested without HTTP.
2. **Strict validation:** `"20"`, `true`, `null`, `NaN`, `Infinity` and unknown fields are rejected.
3. **400 instead of 422** for validation errors, to follow the task.
4. **Consistent success body:** `num1` and `num2` are echoed by every binary operation. The task's division example omits them; they are extra fields, so a client reading `result` is unaffected.
5. **Whole results are integers** (`30`, not `30.0`). Arithmetic is IEEE 754 floating point, so `0.1 + 0.2` gives `0.30000000000000004` and very large integers lose precision. Use `Decimal` for money.
6. **Percentage** means `num2` percent of `num1`. **Modulus** follows Python: the sign follows the divisor. **Square root** takes only `num1`.
7. **Clock:** default zone `Asia/Kolkata`; zones are IANA names checked against a known list; `Cache-Control: no-store` stops stale times.
