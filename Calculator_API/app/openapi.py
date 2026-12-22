"""Remove FastAPI's default 422 from the docs: this API returns 400 for bad input."""
from fastapi import FastAPI


def document_actual_statuses(app: FastAPI) -> None:
    original = app.openapi

    def openapi():
        schema = original()
        for path in schema["paths"].values():
            for operation in path.values():
                operation["responses"].pop("422", None)
        for name in ("HTTPValidationError", "ValidationError"):
            schema.get("components", {}).get("schemas", {}).pop(name, None)
        return schema

    app.openapi = openapi
