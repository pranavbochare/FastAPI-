"""Request and response models (validation + OpenAPI documentation)."""
from typing import Union

from pydantic import BaseModel, ConfigDict, Field

Number = Union[int, float]


class Operand(BaseModel):
    # strict: "20", true and null are rejected instead of silently converted
    model_config = ConfigDict(strict=True, allow_inf_nan=False, extra="forbid")


class TwoNumbers(Operand):
    num1: float = Field(..., examples=[20])
    num2: float = Field(..., examples=[10])


class OneNumber(Operand):
    num1: float = Field(..., examples=[16])


class BinaryResult(BaseModel):
    success: bool = True
    operation: str
    num1: Number
    num2: Number
    result: Number


class UnaryResult(BaseModel):
    success: bool = True
    operation: str
    num1: Number
    result: Number
