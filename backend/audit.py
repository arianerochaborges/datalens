import re

import numpy as np
import pandas as pd

from .conversion import convert, numbers, parse_date
from .imports import cell, check


def profile(series: pd.Series) -> tuple:
    s = series.str.strip()
    full = s.ne("")
    values = s[full]
    freq = values.value_counts()
    kind = "category" if len(freq) <= max(2, len(values) * 0.2) else "text"
    name = str(series.name).lower()
    numeric = numbers(values)
    valid = numeric.notna()
    stats = {}
    rule = None
    explicit = series.attrs.get("types", {}).get(series.name)
    if explicit == "text":
        kind = "text"
    elif explicit == "boolean":
        kind = "boolean"
        rule = values.str.lower().isin(["true", "false"])
    elif explicit == "date":
        kind = "date"
        rule = values.map(lambda v: parse_date(v) is not None).astype(bool)
    elif not len(values):
        kind = explicit or "empty"
    elif not explicit and (
        re.search(
            r"(^|[ _-])(id|cpf|cep|sku|código|code|telefone|phone)($|[ _-])", name
        )
        or values.str.match(r"^0\d+$").any()
    ):
        kind = "id"
    elif not explicit and re.search(r"e[-_ ]?mail", name):
        kind = "email"
        rule = values.str.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+")
    elif (
        not explicit
        and values.str.lower().isin(["true", "false", "sim", "não", "yes", "no"]).all()
    ):
        kind = "boolean"
    elif explicit == "number" or valid.mean() >= 0.8:
        kind = "number"
        rule = valid
        x = numeric[valid].astype(float)
        stats = {
            "min": x.min(),
            "max": x.max(),
            "mean": x.mean(),
            "median": x.median(),
            "std": x.std(ddof=0),
            "q1": x.quantile(0.25),
            "q3": x.quantile(0.75),
        }
    elif values.str.match(
        r"^(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})"
    ).mean() >= 0.8 or name in ("data", "date"):
        kind = "date"
        rule = values.map(lambda v: parse_date(v) is not None)
    invalid = [] if rule is None else rule.index[~rule].tolist()
    issues = {
        "missing": s.index[~full].tolist(),
        "spaces": s.index[full & s.ne(series)].tolist(),
        "invalid": invalid,
    }
    return dict(
        explicit=explicit is not None,
        name=series.name,
        kind=kind,
        unique=len(freq),
        count=len(values),
        top=list(freq.head(5).items()),
        stats=stats,
        issues=issues,
    ), 0 if rule is None else len(values)


def audit(df: pd.DataFrame) -> dict:
    columns = []
    checked = 0
    for _, series in df.items():
        col, n = profile(series)
        checked += n
        columns.append(col)
    duplicates = df.index[df.duplicated()].tolist()
    totals = {
        k: sum(len(c["issues"][k]) for c in columns)
        for k in ("missing", "spaces", "invalid")
    }
    filled = df.size - totals["missing"]
    ratios = [
        filled / df.size,
        1 - len(duplicates) / len(df),
        1 - totals["spaces"] / filled if filled else None,
        1 - totals["invalid"] / checked if checked else None,
    ]
    score = np.mean([v for v in ratios if v is not None]) * 100
    return dict(
        columns=columns,
        duplicates=duplicates,
        totals=totals,
        score=round(score, 1),
        dimensions=[round(v * 100, 1) if v is not None else None for v in ratios],
    )


def transform(df: pd.DataFrame, step: dict) -> tuple:
    op, key, value = step["op"], step["key"], step["value"]
    if op == "dedupe":
        remove = df.duplicated()
    elif op == "drop":
        remove = df.apply(lambda s: s.str.strip().eq("")).any(axis=1)
    else:
        check(key in df)
        old = df[key]
        if op == "replace":
            check(step["match"] != "", "match")
            new = old.mask(old.eq(step["match"]), cell(value))
        elif op == "fill":
            check(cell(value).strip())
            new = old.mask(old.str.strip().eq(""), value)
        elif op in {"meanFill", "medianFill", "modeFill"}:
            kind = profile(old)[0]["kind"]
            if op == "modeFill":
                check(kind in {"text", "category", "boolean"}, "unsuitable")
                freq = old[old.str.strip() != ""].value_counts()
                check(
                    len(freq)
                    and freq.iloc[0] > 1
                    and (freq == freq.iloc[0]).sum() == 1,
                    "unsuitable",
                )
                value = freq.index[0]
            else:
                data = numbers(old).dropna()
                check(kind == "number" and len(data) >= 2, "unsuitable")
                value = str(float(data.mean() if op == "meanFill" else data.median()))
            new = old.mask(old.str.strip().eq(""), value)
        elif op == "isoDate":
            check(profile(old)[0]["kind"] == "date", "unsuitable")

            def iso(v: str) -> str:
                d = parse_date(v.strip())
                if not d:
                    return v
                return d.isoformat(sep=" ") if ":" in v else d.date().isoformat()

            new = old.map(iso)
        elif op == "trim":
            new = old.str.strip()
        elif op == "upper":
            new = old.str.upper()
        elif op == "lower":
            new = old.str.lower()
        else:
            raise ValueError("invalid")
        target = df.attrs.get("types", {}).get(key)
        if target:
            new = convert(new, target)
        changed = df.index[old.ne(new)].tolist()
        df[key] = new
        return df, changed
    check(not remove.all(), "empty")
    return df[~remove].copy(), df.index[remove].tolist()
