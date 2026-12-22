# API Development - Task 3.b

Two small REST APIs built with Python and FastAPI, with documentation, tests and reports.

| Folder | Contents |
|---|---|
| Documentation/ | Fundamentals, architecture diagram, request lifecycle, OpenAPI files |
| Calculator_API/ | 8 operations ([README](Calculator_API/README.md)) |
| Digital_Clock_API/ | Time endpoints and demo clock page ([README](Digital_Clock_API/README.md)) |
| Postman_Collection/ | Collection (105 requests with test scripts) and the script that generates it |
| API_Test_Reports/ | Test case reports (Markdown and CSV) and Newman output |

## Quick start
Start each API as described in its README (ports 8000 and 8001).

## API testing
- **Postman:** Import `Postman_Collection/API_Development.postman_collection.json`, then use *Run collection*.
- **Command line:** `npx newman run Postman_Collection/API_Development.postman_collection.json`
- **Regenerate reports** (both servers running): `pip install httpx` then `python Postman_Collection/build_and_run.py`

## Scope
No database and no authentication: both APIs are stateless and expose nothing private. The 500 path cannot be triggered from outside, so it is covered by a unit test rather than the collection.
