"""Controller layer: map HTTP requests to service calls and shape the response."""
from fastapi import APIRouter

from app.errors import ErrorResponse
from app.schemas import BinaryResult, OneNumber, TwoNumbers, UnaryResult
from app.services import calculator as service

router = APIRouter(
    prefix="/api/calculator",
    tags=["Calculator"],
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)


def clean(value: float):
    """Show 30 rather than 30.0 (only where the integer is exact)."""
    if value.is_integer() and abs(value) <= 2**53:
        return int(value)
    return value


def binary(operation: str, func, body: TwoNumbers) -> BinaryResult:
    result = func(body.num1, body.num2)
    return BinaryResult(operation=operation, num1=clean(body.num1),
                        num2=clean(body.num2), result=clean(result))


@router.post("/add", response_model=BinaryResult)
def add(body: TwoNumbers):
    return binary("addition", service.add, body)


@router.post("/subtract", response_model=BinaryResult)
def subtract(body: TwoNumbers):
    return binary("subtraction", service.subtract, body)


@router.post("/multiply", response_model=BinaryResult)
def multiply(body: TwoNumbers):
    return binary("multiplication", service.multiply, body)


@router.post("/divide", response_model=BinaryResult)
def divide(body: TwoNumbers):
    return binary("division", service.divide, body)


@router.post("/percentage", response_model=BinaryResult, summary="num2 percent of num1")
def percentage(body: TwoNumbers):
    return binary("percentage", service.percentage, body)


@router.post("/power", response_model=BinaryResult, summary="num1 to the power num2")
def power(body: TwoNumbers):
    return binary("power", service.power, body)


@router.post("/modulus", response_model=BinaryResult)
def modulus(body: TwoNumbers):
    return binary("modulus", service.modulus, body)


@router.post("/sqrt", response_model=UnaryResult, summary="Square root of num1")
def sqrt(body: OneNumber):
    return UnaryResult(operation="square_root", num1=clean(body.num1),
                       result=clean(service.square_root(body.num1)))
