from datetime import datetime
from decimal import Decimal, InvalidOperation

from exception.marketplace_exceptions import InvalidInputError


def read_text(prompt, max_length=100):
    value = input(prompt).strip()
    if not value:
        raise InvalidInputError("This value cannot be empty")
    if len(value) > max_length:
        raise InvalidInputError(f"Maximum {max_length} characters allowed")
    return value


def read_email(prompt):
    value = read_text(prompt)
    name, _, domain = value.partition("@")
    if not name or "." not in domain or " " in value:
        raise InvalidInputError("Enter a valid email, for example name@mail.com")
    return value


def read_int(prompt):
    value = input(prompt).strip()
    if not value.isdecimal() or not 0 < int(value) <= 1_000_000_000:
        raise InvalidInputError("Enter a positive whole number")
    return int(value)


def read_amount(prompt):
    try:
        value = Decimal(input(prompt).strip())
    except InvalidOperation:
        raise InvalidInputError("Enter a number, for example 5000") from None
    if not value.is_finite() or not 0 < value < 100_000_000:
        raise InvalidInputError("Amount must be between 0 and 100000000")
    return value.quantize(Decimal("0.01"))


def read_date(prompt):
    try:
        return datetime.strptime(input(prompt).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise InvalidInputError("Enter the date as YYYY-MM-DD") from None


def read_skills(prompt):
    names = [part.strip() for part in input(prompt).split(",") if part.strip()]
    unique = list({name.lower(): name for name in names}.values())
    if not unique or any(len(name) > 50 for name in unique):
        raise InvalidInputError("Enter skills separated by commas (50 characters each)")
    return unique