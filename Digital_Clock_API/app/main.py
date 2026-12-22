from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.errors import register_error_handlers
from app.middleware import register_request_logging
from app.openapi import document_actual_statuses
from app.routers import clock

app = FastAPI(title="Digital Clock API", version="1.0.0",
              description="Current date and time by timezone and format.")
register_request_logging(app)
register_error_handlers(app)
app.include_router(clock.router)
# Demo frontend at "/". Mounted last so it never hides the API routes.
app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="frontend")
document_actual_statuses(app)
