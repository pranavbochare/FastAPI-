# API Fundamentals

Examples refer to the two APIs in this repository.

## WHAT

### What is an API?
An Application Programming Interface is an agreed contract that lets one program ask another to do something. The caller needs to know what to send and what comes back, not how it works inside. Our clock page asks "what time is it in Asia/Tokyo?" without knowing how the server works it out.

### What is a REST API?
REST (Representational State Transfer) is an architectural style for APIs over HTTP. Its main ideas:
- **Client-server:** the user interface and the server are separate.
- **Stateless:** each request carries everything needed to process it.
- **Resources identified by URLs**, acted on with standard HTTP methods.
- **Uniform responses:** standard status codes and a data format such as JSON.
- **Cacheable and layered:** responses say whether they may be cached; proxies can sit in between.

Note: a calculator is a set of *actions*, not stored resources, so `POST /api/calculator/add` is an RPC-style HTTP API. It follows REST conventions (statelessness, status codes, JSON) but is not strictly resource-oriented.

### What are HTTP and HTTPS?
HTTP (HyperText Transfer Protocol) is the request-response protocol of the web. HTTPS is HTTP carried over TLS, which encrypts the traffic, detects tampering and proves the server's identity. Production APIs should use HTTPS; our local development servers use HTTP.

### What are endpoints, requests and responses?
- **Endpoint:** a method plus a path, e.g. `POST /api/calculator/divide`.
- **Request:** method, URL, headers, and optionally parameters and a body.
- **Response:** status code, headers and usually a body.

```http
POST /api/calculator/add HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"num1": 20, "num2": 10}
```
```http
HTTP/1.1 200 OK
content-type: application/json

{"success":true,"operation":"addition","num1":20,"num2":10,"result":30}
```

### What is JSON?
JavaScript Object Notation, a text format for data. Types: object, array, string, number, boolean, `null`. It has no `NaN`, `Infinity` or date type, which is why our clock sends date and time as strings.

### Frontend, backend and API
| Part | Role | Example here |
|---|---|---|
| Frontend | What the user sees and touches | `static/index.html` |
| Backend | Rules, processing, data access on the server | FastAPI app and services |
| API | The contract between them | `/api/clock/...` |

## WHY

### Why do applications need APIs?
To separate concerns. One backend can serve a website, a mobile app and partner systems; each side can change independently as long as the contract holds.

### Why can't the frontend manage all business logic and database operations?
The frontend runs on the user's device, so the user can read and change it. Database credentials there would be exposed, and any check could be bypassed by calling the server directly. Rules must be enforced on the server. Keeping logic in one place also avoids different behaviour across clients. Frontend validation is still useful for quick feedback, but it is a convenience, not a security control.

### How do APIs support communication between applications?
They use language-neutral standards (HTTP, JSON). A Python backend can serve a JavaScript page, an Android app or another company's Java service. OpenAPI describes the contract in a machine-readable form.

### Why are authentication, authorization and validation important?
- **Authentication:** who are you? (password, token, API key)
- **Authorization:** what are you allowed to do? (a user may view a vehicle but not delete it)
- **Validation:** is the input acceptable? It prevents crashes, bad data and many attacks.

## HOW

### How does a request travel from client to server?
DNS resolves the host name, a TCP connection opens, TLS is negotiated (HTTPS), the HTTP request is sent, it may pass a load balancer or gateway, and reaches the application server (Uvicorn), which hands it to FastAPI.

### How does the backend process it?
Middleware, routing, authentication (if any), validation, controller, service, database (if any), then the response. See `API_Workflow.md`.

### How does an API interact with a database?
The service layer calls a data-access layer, which runs parameterised queries (never string-concatenated SQL) through a driver or ORM such as SQLAlchemy, inside a transaction where needed. The rows are converted to a response model. These two APIs store nothing, so they have no database. Illustration only:

```python
def get_vehicle(db, vehicle_id: int):
    return db.execute("SELECT id, plate FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
```

### How are responses and errors returned?
As a status code plus a JSON body. Every error here has the same shape:
```json
{"success": false, "error": {"code": "DIVISION_BY_ZERO", "message": "Division by zero is not allowed"}}
```

## WHEN

### When should we create an API?
When another program needs a capability or data: a separate frontend, a mobile app, another service or a partner. A single script with no other consumer does not need one.

### GET, POST, PUT, PATCH, DELETE
| Method | Use | Safe | Idempotent |
|---|---|---|---|
| GET | Read | Yes | Yes |
| POST | Create, or run an action | No | No |
| PUT | Replace a whole resource | No | Yes |
| PATCH | Change part of a resource | No | Not guaranteed |
| DELETE | Remove | No | Yes |

*Idempotent* means repeating the request leaves the server in the same state as sending it once.

### When should authentication and authorization be applied?
Whenever data is private, an action changes data, usage costs money or must be limited, or different users have different rights. These learning APIs expose no data and change nothing, so they have none. A public deployment would still need HTTPS and rate limiting.

### Which status code when?
| Code | Meaning | Used here |
|---|---|---|
| 200 | Success | Yes |
| 201 | Resource created | No |
| 204 | Success, no body | No |
| 400 | Invalid input | Yes |
| 401 | Not authenticated | No |
| 403 | Authenticated but not allowed | No |
| 404 | Not found | Yes |
| 405 | Method not allowed | Yes |
| 409 | Conflict | No |
| 422 | Well-formed but unprocessable (FastAPI's default for validation) | Replaced with 400, as the task requires |
| 429 | Too many requests | No |
| 500 | Unexpected server error | Yes |

## FastAPI vs Flask
| Topic | FastAPI | Flask |
|---|---|---|
| Interface | ASGI, native async | WSGI; async views supported in a limited way |
| Validation | Built in via Pydantic and type hints | Manual or extension |
| OpenAPI / Swagger | Generated automatically | Extension needed |
| Style | Opinionated about typing | Minimal and very flexible |

**Decision: FastAPI**, because validation and Swagger documentation are deliverables and come built in.
