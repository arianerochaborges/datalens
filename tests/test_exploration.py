import base64
import json

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.main import Exploration, Job, app
from backend.worker import process


def analyze(rows, **options):
    data = base64.b64encode(("x,y,date\n" + rows).encode()).decode()
    return process(
        Job(
            data=data, ext="csv", exploration=Exploration(column="x", **options)
        ).model_dump()
    )


def test_boundaries():
    result = analyze("0,4,\n1,3,\n2,2,\n3,1,\n4,0,\n", bins=2, other="y")
    assert [b["ids"] for b in result["bins"]] == [[0, 1], [2, 3, 4]]
    assert result["stats"]["median"] == 2
    assert result["stats"]["variance"] == 2
    assert result["stats"]["p95"] == pytest.approx(3.8)
    assert result["mode"] is None
    assert result["pair"]["matrix"][0][1]["r"] == pytest.approx(-1)


def test_missing_and_months():
    result = analyze(
        "1,2,2025-01-01\n3,,31/01/2025\n,3,01/01/2025\n4,8,31/02/2025\n",
        calendar="date",
        other="y",
    )
    assert result["months"] == [{"month": "2025-01", "mean": 2, "ids": [0, 1]}]
    assert result["pair"]["ids"] == [0, 3]
    assert result["pair"]["matrix"][0][1] == {"n": 2, "r": None}
    assert result["excluded"] == 1


def test_constant_and_small():
    result = analyze("4,3,\n" * 3, other="y")
    assert result["mode"] == 4
    assert result["pair"]["matrix"][0][1]["r"] is None
    assert result["bins"] == [{"low": 4, "high": 4, "ids": [0, 1, 2]}]
    assert analyze("1,,\n")["stats"]["std"] == 0


def test_extreme_and_zero_iqr():
    result = analyze("1,,\n" * 7 + "1e99,,\ninf,,\n", central=True)
    assert result["outliers"] == [7]
    assert result["excluded"] == 1
    assert result["whiskers"] == [1, 1]
    assert sum(len(b["ids"]) for b in result["bins"]) == 7
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize("bins", [1, 51, 2.7])
def test_limits(bins):
    with pytest.raises(ValidationError):
        Exploration(column="x", bins=bins)


def test_api_replay():
    data = base64.b64encode(b"id,x\n1,4\n1,4\n2,9\n").decode()
    payload = {
        "data": data,
        "ext": "csv",
        "exploration": {"column": "x"},
        "steps": [{"op": "dedupe"}],
    }
    result = TestClient(app).post("/api/v1/analyze", json=payload).json()
    assert result["used"] == 2
    assert result["bins"][-1]["ids"] == [2]


def test_schema_and_conflicting_modes():
    client = TestClient(app)
    body = {"data": "YSxiCjEsMgo=", "ext": "csv", "exploration": {"column": "a"}}
    assert (
        client.post("/api/v1/analyze", json={**body, "preview": True}).status_code
        == 422
    )
    spec = client.get("/openapi.json").json()["components"]["schemas"]
    assert {
        "ExplorationResult",
        "Audit",
        "DetectionResult",
        "Finding",
        "Failure",
    } <= spec.keys()
