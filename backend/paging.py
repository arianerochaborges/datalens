"""Slice a replayed table without changing its original indices."""

import pandas as pd

from .imports import check


def select_page(
    df: pd.DataFrame,
    *,
    offset: int,
    limit: int,
    query: str,
    column: str | None,
    ids: list[int] | None,
) -> dict:
    check(column is None or column in df, "column")
    if ids is not None:
        df = df.loc[df.index.isin(ids)]
    if query:
        needle = query.casefold()
        columns = [column] if column is not None else df.columns
        matches = pd.Series(False, index=df.index)
        for key in columns:
            matches |= (
                df[key].str.casefold().str.contains(needle, regex=False, na=False)
            )
        df = df.loc[matches]
    page = df.iloc[offset : offset + limit]
    return {
        "headers": df.columns.tolist(),
        "ids": page.index.tolist(),
        "rows": page.values.tolist(),
        "total": len(df),
        "offset": offset,
        "limit": limit,
    }
