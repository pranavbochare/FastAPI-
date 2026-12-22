from fastapi import APIRouter, Depends, Query, Response

from app.errors import ErrorResponse
from app.schemas import TimeResponse
from app.services import clock as service


def no_cache(response: Response):
    response.headers["Cache-Control"] = "no-store"


router = APIRouter(
    prefix="/api/clock",
    tags=["Clock"],
    dependencies=[Depends(no_cache)],
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)

OptionalTz = Query(service.DEFAULT_TIMEZONE, description="IANA timezone name")


@router.get("/current", response_model=TimeResponse)
def current():
    return service.get_time(service.DEFAULT_TIMEZONE)


@router.get("/timezone", response_model=TimeResponse)
def by_timezone(tz: str = Query(..., description="IANA name", examples=["Europe/London"])):
    return service.get_time(tz)


@router.get("/format/12h", response_model=TimeResponse)
def format_12h(tz: str = OptionalTz):
    return service.get_time(tz, "12-hour")


@router.get("/format/24h", response_model=TimeResponse)
def format_24h(tz: str = OptionalTz):
    return service.get_time(tz, "24-hour")
