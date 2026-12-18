import pandas as pd

from .audit import numbers, profile
from .imports import check


def detect(
    df: pd.DataFrame, column: str, factor: float, z: float, contamination: float
) -> dict:
    from sklearn.ensemble import IsolationForest

    check(column in df and profile(df[column])[0]["kind"] == "number", "sample")
    x = numbers(df[column]).dropna()
    check(len(x) >= 20 and x.nunique() > 1, "sample")
    scale = x.std(ddof=0)
    check(scale > 0, "sample")
    standard = (x - x.mean()) / scale
    q1, q3 = x.quantile([0.25, 0.75])
    width = q3 - q1
    lower, upper = q1 - factor * width, q3 + factor * width
    model = IsolationForest(
        n_estimators=100, contamination=contamination, random_state=42, n_jobs=1
    )
    matrix = standard.to_numpy().reshape(-1, 1)
    scores = -model.fit(matrix).decision_function(matrix)
    found = []
    for (index, value), score in zip(x.items(), scores, strict=True):
        flags = [
            bool(width > 0 and not lower <= value <= upper),
            bool(abs(standard[index]) > z),
            bool(score > 0),
        ]
        if any(flags):
            found.append(
                dict(id=index, value=value, z=standard[index], score=score, flags=flags)
            )
    return dict(
        column=column,
        used=len(x),
        excluded=len(df) - len(x),
        bounds=[lower, upper] if width > 0 else None,
        found=found,
        factor=factor,
        z=z,
        contamination=contamination,
    )
