import base64

import pytest
from pydantic import ValidationError

from backend.main import Job
from backend.worker import validated_result


def run(**options):
    rows = ["a,b", "Straße,1", "Straße,1", "2,[.*]"] + [
        f"a{i},{i}" for i in range(3, 24)
    ]
    data = base64.b64encode("\n".join(rows).encode()).decode()
    return validated_result(Job(data=data, ext="csv", **options).model_dump())


def test_page_after_replay():
    steps = [dict(op="dedupe"), dict(op="rename", key="b", value="B")]
    page = run(steps=steps, page=dict(ids=[12, 4, 4, 1, 2], offset=1, limit=2))
    assert page == dict(
        headers=["a", "B"],
        rows=[["a4", "4"], ["a12", "12"]],
        ids=[4, 12],
        offset=1,
        limit=2,
        total=3,
    )
    assert run(steps=steps, page=dict(query=".*", column="B"))["ids"] == [2]
    assert run(page=dict(query="STRASSE"))["ids"] == [0, 1]
    assert run(page=dict(query="STRASSE", column="b"))["total"] == 0
    assert run(page=dict(ids=[]))["rows"] == []
    assert run(page=dict(offset=24))["ids"] == []
    with pytest.raises(ValueError, match="column"):
        run(steps=steps, page=dict(column="b"))


def test_compact_preserves_complete_audit():
    steps = [dict(op="replace", key="a", match="a22", value="changed")]
    compact = run(steps=steps, compact=True)
    full = run(steps=steps)
    assert len(full["rows"]) == compact["total"] == 24
    assert len(compact["rows"]) == len(compact["ids"]) == 10
    assert compact["examples"] == [dict(id=22, before="a22", after="changed")]
    for field in ("history", "duplicates", "score", "columns", "dimensions", "totals"):
        assert compact[field] == full[field]
    assert run(steps=steps, page=dict(query="changed"))["ids"] == [22]


@pytest.mark.parametrize(
    "page",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"ids": [True]},
        {"ids": [-1]},
        {"ids": [200000]},
        {"query": "q" * 161},
    ],
)
def test_bounds(page):
    with pytest.raises(ValidationError):
        run(page=page)


def test_conflict():
    with pytest.raises(ValidationError):
        run(page={}, preview=True)
