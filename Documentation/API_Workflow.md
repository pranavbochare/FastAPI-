# Request-Response Lifecycle

## Successful request
```mermaid
sequenceDiagram
    participant C as Client
    participant M as Middleware
    participant R as Router + validation
    participant S as Service
    C->>M: POST /api/calculator/divide {"num1":20,"num2":5}
    M->>R: start timer, pass request on
    R->>R: match route, parse JSON, validate types
    R->>S: divide(20, 5)
    S-->>R: 4
    R-->>M: 200 response model
    M-->>C: 200 {"success":true,"operation":"division",...,"result":4}
    M->>M: log method, path, status, duration
```

1. The client builds the request and sends it over TCP (and TLS for HTTPS).
2. Uvicorn parses the HTTP message and passes it to FastAPI.
3. Middleware records the start time.
4. The router matches method and path: unknown path gives 404, wrong method 405.
5. Pydantic validates the body or parameters; failures give 400.
6. The controller calls the service.
7. The service applies business rules (and would query a database here).
8. The controller builds the response model, serialised to JSON.
9. The middleware logs the result and the response travels back.
10. The client checks the status code, then reads the body.

## Failure paths
| Situation | Raised by | Status | `error.code` |
|---|---|---|---|
| Malformed JSON | Validation | 400 | `MALFORMED_JSON` |
| Field missing | Validation | 400 | `MISSING_PARAMETER` |
| Wrong type, null, extra field | Validation | 400 | `INVALID_INPUT` |
| Divide or modulus by zero | Service | 400 | `DIVISION_BY_ZERO` |
| Square root of a negative | Service | 400 | `NEGATIVE_SQUARE_ROOT` |
| Result not a real number | Service | 400 | `INVALID_OPERATION` |
| Result too large | Service | 400 | `RESULT_OUT_OF_RANGE` |
| Unknown timezone | Service | 400 | `INVALID_TIMEZONE` |
| Unknown path | Router | 404 | `NOT_FOUND` |
| Wrong method | Router | 405 | `METHOD_NOT_ALLOWED` |
| Bug / unexpected | Anywhere | 500 | `INTERNAL_SERVER_ERROR` |

## How the frontend consumes the clock
The page calls `/api/clock/format/24h` once a second, turns the hours, minutes and seconds into hand angles (analog), and shows the text (digital; the 12-hour endpoint when ticked). The server's clock is the source of truth, so a wrong clock on the user's device does not affect the display. Polling is simple but costs one or two requests per second per viewer; a larger product would fetch occasionally and tick locally.

## Implementation log (learning stages)
1. Studied the fundamentals: `API_Fundamentals.md`.
2. Chose FastAPI and a router/service layout: `API_Architecture.md`.
3. Built the Calculator API with a single error format and unit tests.
4. Built the Digital Clock API and a demo page.
5. Wrote the API test cases, ran them over HTTP and with Newman.
6. Exported the OpenAPI files.
