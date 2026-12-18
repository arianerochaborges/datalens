import base64
import csv
import io

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.main import Job, app
from backend.worker import validated_result


def run(
    *steps, rows="sku,lot,cost\nA,1,001\nA,2,6\n A ,1,7\nB,,8\n", rules=None, **options
):
    job = Job(
        data=base64.b64encode(rows.encode()).decode(),
        ext="csv",
        steps=list(steps),
        rules=rules or [],
        **options,
    )
    return validated_result(job.model_dump())


def step(op, key, value="", **extra):
    return dict(op=op, key=key, value=value, **extra)


def test_rule_follows_source_even_after_name_reuse():
    rules = [{"kind": "key", "column": "sku", "additional": ["lot"]}]
    first = step("rename", "sku", "item")
    second = step("removeColumn", "lot")
    third = step("rename", "cost", "lot")
    original = run(rules=rules)
    assert original["findings"][0]["ids"] == [0, 2]
    assert original["findings"][0]["checked"] == 3
    renamed = run(first, rules=rules)
    assert renamed["findings"][0]["labels"] == ["item", "lot"]
    assert renamed["origins"] == ["sku", "lot", "cost"]
    removed = run(first, second, third, rules=rules)
    assert removed["headers"] == ["item", "lot"]
    assert removed["origins"] == ["sku", "cost"]
    assert not removed["findings"][0]["active"]
    assert removed["findings"][0]["ids"] == []
    assert run(first, rules=rules) == renamed
    assert run(rules=rules) == original


@pytest.mark.parametrize("name", ["", "lot", "sku", " space", "line\nbreak", "x" * 101])
def test_bad_header(name):
    with pytest.raises(ValueError):
        run(step("rename", "sku", name))


def test_keep_last_column():
    with pytest.raises(ValueError, match="lastColumn"):
        run(
            step("removeColumn", "sku"),
            step("removeColumn", "lot"),
            step("removeColumn", "cost"),
        )


def test_exact_replacement_and_safe_export():
    result = run(step("replace", "sku", "=2+3", match="A"))
    assert result["history"] == [[0, 1]]
    assert result["rows"][2][0] == " A "
    output = run(
        step("rename", "sku", "@key"),
        step("replace", "@key", "=2+3", match="A"),
        step("removeColumn", "lot"),
        export="csv",
    )
    rows = list(
        csv.reader(io.StringIO(base64.b64decode(output["file"]).decode("utf-8-sig")))
    )
    assert rows[:2] == [["'@key", "cost"], ["'=2+3", "001"]]


def test_numeric_type_overrides_id_and_follows_rename():
    steps = [
        step("convert", "cost", "number"),
        step("rename", "cost", "id"),
        step("dedupe", ""),
    ]
    result = run(*steps)
    assert result["columns"][2]["kind"] == "number"
    assert result["columns"][2]["explicit"]
    assert result["rows"][0][2] == "1"
    assert run(*steps, exploration={"column": "id"})["used"] == 4
    assert run(*steps, step("convert", "id", "text"))["columns"][2]["kind"] == "text"
    with pytest.raises(ValueError, match="conversion"):
        run(*steps, step("replace", "id", "oops", match="1"))


@pytest.mark.parametrize(
    ("target", "value", "expected"),
    [
        ("boolean", "sim", "true"),
        ("boolean", "0", "false"),
        ("date", "29/02/2024", "2024-02-29"),
        ("number", "-3.5e-4", "-0.00035"),
        ("number", "9007199254740993", "9007199254740993"),
        ("text", "002", "002"),
    ],
)
def test_convert(target, value, expected):
    result = run(step("convert", "v", target), rows=f"v,k\n{value},1\n,2\n")
    assert result["rows"] == [[expected, "1"], ["", "2"]]
    assert result["columns"][0]["kind"] == target


@pytest.mark.parametrize(
    ("target", "value"),
    [
        ("number", "inf"),
        ("number", "1e9000"),
        ("date", "31/02/2025"),
        ("boolean", "unknown"),
        ("custom", "x"),
    ],
)
def test_reject_invalid_cast(target, value):
    with pytest.raises(ValueError, match="conversion"):
        run(step("convert", "v", target), rows=f"v,k\n{value},1\n")


@pytest.mark.parametrize(
    "additional", [["sku"], ["lot", "lot"], ["a", "b", "c", "d", "e"]]
)
def test_invalid_key(additional):
    with pytest.raises(ValidationError):
        run(rules=[dict(kind="key", column="sku", additional=additional)])


def test_api_rejects_last_column():
    response = TestClient(app).post(
        "/api/v1/analyze",
        json={
            "data": "YSxiCjEsMgo=",
            "ext": "csv",
            "steps": [step("removeColumn", "a"), step("removeColumn", "b")],
        },
    )
    assert response.status_code == 422 and response.json() == {"error": "lastColumn"}
