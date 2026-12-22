"""Business logic. Knows nothing about HTTP, so it can be tested on its own."""
import math

from app.errors import APIError


def _finite(value) -> float:
    if isinstance(value, complex):
        raise APIError("INVALID_OPERATION", "The result is not a real number")
    if not math.isfinite(value):
        raise APIError("RESULT_OUT_OF_RANGE", "The result is too large to represent")
    return value


def add(a: float, b: float) -> float:
    return _finite(a + b)


def subtract(a: float, b: float) -> float:
    return _finite(a - b)


def multiply(a: float, b: float) -> float:
    return _finite(a * b)


def divide(a: float, b: float) -> float:
    if b == 0:
        raise APIError("DIVISION_BY_ZERO", "Division by zero is not allowed")
    return _finite(a / b)


def percentage(a: float, b: float) -> float:
    """b percent of a: percentage(200, 10) == 20."""
    return _finite(a * (b / 100))


def modulus(a: float, b: float) -> float:
    """Python semantics: the result takes the sign of the divisor."""
    if b == 0:
        raise APIError("DIVISION_BY_ZERO", "Modulus by zero is not allowed")
    return _finite(a % b)


def power(a: float, b: float) -> float:
    if a == 0 and b < 0:
        raise APIError("DIVISION_BY_ZERO", "Zero cannot be raised to a negative power")
    try:
        return _finite(a ** b)
    except OverflowError:
        raise APIError("RESULT_OUT_OF_RANGE", "The result is too large to represent")


def square_root(a: float) -> float:
    if a < 0:
        raise APIError("NEGATIVE_SQUARE_ROOT", "Square root of a negative number is not allowed")
    return math.sqrt(a)
