"""Logs every request with its status code and duration."""
import logging
import time

from fastapi import FastAPI, Request

logger = logging.getLogger("api")


def register_request_logging(app: FastAPI) -> None:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        ms = (time.perf_counter() - start) * 1000
        logger.info("%s %s %s %.1fms", request.method, request.url.path, response.status_code, ms)
        return response
