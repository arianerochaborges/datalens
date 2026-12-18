"""Descriptive analysis on the current version, retaining source row identities."""

import numpy as np
import pandas as pd

from .audit import profile
from .conversion import numbers, parse_date
from .imports import check


def histogram(x: pd.Series, bins: int) -> list[dict]:
    lo, hi = float(x.min()), float(x.max())
    if lo == hi:
        return [{"low": lo, "high": hi, "ids": x.index.tolist()}]
    edges = np.unique(np.linspace(lo, hi, bins + 1))
    group = np.searchsorted(edges[1:-1], x, side="right")
    return [
        {"low": float(a), "high": float(b), "ids": x.index[group == i].tolist()}
        for i, (a, b) in enumerate(zip(edges[:-1], edges[1:], strict=True))
    ]


def distribution(x: pd.Series, bins: int, central: bool) -> dict:
    q1, median, q3 = x.quantile([0.25, 0.5, 0.75])
    width = q3 - q1
    # Quartiles interpolated between observations need not be observed values.
    inside = x.between(q1 - 1.5 * width, q3 + 1.5 * width)
    core = x[inside]
    counts = x.value_counts()
    return dict(
        stats=dict(
            min=x.min(),
            q1=q1,
            median=median,
            q3=q3,
            max=x.max(),
            mean=x.mean(),
            std=x.std(ddof=0),
            variance=x.var(ddof=0),
            span=x.max() - x.min(),
            p05=x.quantile(0.05),
            p95=x.quantile(0.95),
        ),
        mode=float(counts.index[0])
        if counts.iloc[0] > 1 and (counts == counts.iloc[0]).sum() == 1
        else None,
        whiskers=[core.min(), core.max()],
        outliers=x.index[~inside].tolist(),
        bins=histogram(core if central else x, bins),
    )


def association(frame: pd.DataFrame, x: str, y: str) -> dict:
    pair = frame[[x, y]].dropna()
    # Evaluate each pair once. Missing-value masks remain pair specific.
    values = frame.to_numpy(dtype=float).T
    matrix = [[None for _ in values] for _ in values]
    finite = np.isfinite(values)

    def unit(v: np.ndarray) -> np.ndarray:
        delta = v - v[0]
        scaled = delta / np.max(np.abs(delta))
        centered = scaled - scaled.mean()
        return centered / np.linalg.norm(centered)

    for i, left in enumerate(values):
        for j in range(i + 1):
            valid = finite[i] & finite[j]
            a, b = left[valid], values[j, valid]
            r = None
            if len(a) >= 3 and np.ptp(a) > 0 and np.ptp(b) > 0:
                r = 1.0 if i == j else float(np.clip(unit(a) @ unit(b), -1, 1))
            matrix[i][j] = matrix[j][i] = {"n": len(a), "r": r}
    return dict(
        names=frame.columns.tolist(),
        matrix=matrix,
        ids=pair.index.tolist(),
        x=pair[x].tolist(),
        y=pair[y].tolist(),
    )


def explore(
    df: pd.DataFrame,
    column: str,
    bins: int,
    central: bool,
    other: str | None,
    calendar: str | None,
) -> dict:
    check(column in df and profile(df[column])[0]["kind"] == "number", "sample")
    x = numbers(df[column]).dropna()
    check(len(x) > 0, "sample")
    result = distribution(x, bins, central)
    result.update(
        column=column,
        used=len(x),
        excluded=len(df) - len(x),
        central=central,
        requested=bins,
    )
    if other is not None:
        check(
            other in df
            and other != column
            and profile(df[other])[0]["kind"] == "number"
        )
        selected = [column, other]
        for key in df:
            if len(selected) >= 10:
                break
            if key not in selected and profile(df[key])[0]["kind"] == "number":
                selected.append(key)
        frame = pd.DataFrame({k: numbers(df[k]) for k in selected})
        result["pair"] = association(frame, column, other)
    if calendar is not None:
        check(calendar in df and profile(df[calendar])[0]["kind"] == "date")
        months = (
            df.loc[x.index, calendar]
            .str.strip()
            .map(lambda s: d.strftime("%Y-%m") if (d := parse_date(s)) else None)
        )
        result["calendar"] = calendar
        result["months"] = [
            dict(month=key, mean=group.mean(), ids=group.index.tolist())
            for key, group in x.groupby(months)
        ]
    return result
