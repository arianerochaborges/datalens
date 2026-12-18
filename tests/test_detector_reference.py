"""Compare methods on a fixed asymmetric sample, including mild extremes."""

from statistics import mean, pstdev, quantiles

import pandas as pd
import pytest

from backend.anomalies import detect


def test_detector_reference():
    values = [-80, *range(38), 65, 160]
    frame = pd.DataFrame({"x": [str(v) for v in values]})
    result = detect(frame, "x", factor=1.5, z=3, contamination=0.1)
    q1, _, q3 = quantiles(values, n=4, method="inclusive")
    assert result["bounds"] == [q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)] == [-21, 59]
    scores = [(v - mean(values)) / pstdev(values) for v in values]
    ids = [[r["id"] for r in result["found"] if r["flags"][i]] for i in range(3)]
    assert ids[0] == [0, 39, 40]
    assert ids[1] == [i for i, z in enumerate(scores) if abs(z) > 3] == [0, 40]
    for row in result["found"]:
        assert row["z"] == pytest.approx(scores[row["id"]])
    # Regression baseline for the pinned scikit-learn model and seed 42.
    assert ids[2] == [0, 1, 39, 40]
    assert [r["score"] for r in result["found"]] == pytest.approx(
        [0.32554338, 0.02662451, 0.20395889, 0.33506303], abs=1e-6
    )
