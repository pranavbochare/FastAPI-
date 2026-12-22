from fastapi import FastAPI

from app.errors import register_error_handlers
from app.middleware import register_request_logging
from app.openapi import document_actual_statuses
from app.routers import calculator

app = FastAPI(title="Calculator API", version="1.0.0",
              description="Basic arithmetic over REST. All errors share one JSON shape.")
register_request_logging(app)
register_error_handlers(app)
app.include_router(calculator.router)
document_actual_statuses(app)
