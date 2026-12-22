"""One error shape for every failure:
{"success": false, "error": {"code": "...", "message": "..."}}
"""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

logger = logging.getLogger("api")


class APIError(Exception):
    """An expected, client-caused failure raised by the service layer."""

    def __init__(self, code: str, message: str, status_code: int = 400):
        super().__init__(message)
        self.code, self.message, self.status_code = code, message, status_code


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


def error_response(status: int, code: str, message: str, headers=None) -> JSONResponse:
    body = {"success": False, "error": {"code": code, "message": message}}
    return JSONResponse(body, status_code=status, headers=headers)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(APIError)
    async def handle_api_error(request: Request, exc: APIError):
        logger.warning("%s %s -> %s %s", request.method, request.url.path,
                       exc.status_code, exc.code)
        return error_response(exc.status_code, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def handle_validation(request: Request, exc: RequestValidationError):
        first = exc.errors()[0]
        field = ".".join(str(p) for p in first["loc"][1:]) or "body"
        if first["type"] == "json_invalid":
            code, message = "MALFORMED_JSON", "Request body is not valid JSON"
        elif first["type"] == "missing":
            code, message = "MISSING_PARAMETER", f"'{field}' is required"
        else:
            code, message = "INVALID_INPUT", f"'{field}': {first['msg']}"
        logger.warning("%s %s -> 400 %s (%s)", request.method, request.url.path, code, field)
        return error_response(400, code, message)

    @app.exception_handler(HTTPException)
    async def handle_http(request: Request, exc: HTTPException):
        codes = {400: "BAD_REQUEST", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}
        logger.warning("%s %s -> %s", request.method, request.url.path, exc.status_code)
        return error_response(exc.status_code, codes.get(exc.status_code, "HTTP_ERROR"),
                              str(exc.detail), exc.headers)

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception):
        # Full traceback goes to the server log, never to the client.
        logger.error("Unhandled error on %s %s", request.method, request.url.path, exc_info=exc)
        return error_response(500, "INTERNAL_SERVER_ERROR", "An unexpected error occurred")
