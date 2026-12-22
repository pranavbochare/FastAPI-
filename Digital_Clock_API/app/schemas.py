from pydantic import BaseModel


class TimeResponse(BaseModel):
    success: bool = True
    time: str
    date: str
    timezone: str
    format: str
