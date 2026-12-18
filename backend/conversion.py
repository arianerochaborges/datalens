"""Lossless lexical conversion, keeping exports as literal text."""

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

import numpy as np
import pandas as pd

from .imports import check

BOOL = {
    "true": "true",
    "1": "true",
    "yes": "true",
    "sim": "true",
    "false": "false",
    "0": "false",
    "no": "false",
    "não": "false",
}
NUMERIC = re.compile(r"[+-]?(?:[0-9]+(?:[.,][0-9]*)?|[.,][0-9]+)(?:[eE][+-]?[0-9]+)?")


def numbers(values: pd.Series) -> pd.Series:
    parsed = pd.to_numeric(
        values.str.strip().str.replace(",", ".", regex=False), errors="coerce"
    ).astype(float)
    return parsed.where(np.isfinite(parsed) & parsed.abs().le(1e100))


def parse_date(value: str) -> datetime | None:
    for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, pattern)
        except ValueError:
            pass
    return None


def convert(series: pd.Series, target: str) -> pd.Series:
    check(target in {"number", "boolean", "date", "text"}, "conversion")
    if target == "text":
        return series.copy()

    def normalize(raw: str) -> str:
        value = raw.strip()
        if not value:
            return raw
        if target == "boolean":
            check(value.lower() in BOOL, "conversion")
            return BOOL[value.lower()]
        if target == "date":
            parsed = parse_date(value)
            if parsed is None:
                raise ValueError("conversion")
            return (
                parsed.isoformat(sep=" ") if ":" in value else parsed.date().isoformat()
            )
        check(NUMERIC.fullmatch(value), "conversion")
        try:
            number = Decimal(value.replace(",", "."))
        except InvalidOperation as exc:
            raise ValueError("conversion") from exc
        if number.is_zero():
            return "0"
        check(
            -100 <= number.adjusted() <= 100 and number.copy_abs() <= Decimal("1e100"),
            "conversion",
        )
        result = format(number, "f")
        if "." in result:
            result = result.rstrip("0").rstrip(".")
        check(len(result) <= 4096, "conversion")
        return result

    converted = series.map(normalize)
    if target == "number":
        check(
            numbers(converted[converted.str.strip() != ""]).notna().all(), "conversion"
        )
    return converted
