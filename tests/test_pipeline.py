import base64
from io import BytesIO

import openpyxl
import pytest
from fastapi.testclient import TestClient

from backend.audit import audit
from backend.imports import parse
from backend.main import Job, app
from backend.worker import process

client = TestClient(app)


def job(data=b"a,b\n1,2\n", ext="csv", **options):
    return Job(data=base64.b64encode(data).decode(), ext=ext, **options).model_dump()


def test_score():
    result = audit(parse(b"id,email\n01, a@b.com\n02,bad\n02,bad\n03,\n", "csv")[0])
    assert result["dimensions"] == [87.5, 75, 85.7, 33.3]
    assert result["score"] == 70.4
    assert result["duplicates"] == [2]
    assert result["columns"][0]["kind"] == "id"


def test_not_applicable():
    assert process(job(b"x,y\n,\n"))["dimensions"] == [0, 100, None, None]


def test_json():
    result = process(job(b'[{"id":"001","item":null},{"item":true}]', "json"))
    assert result["rows"] == [["001", ""], ["", "True"]]


def test_excel():
    book = openpyxl.Workbook()
    book.active.append(["id"])
    book.active.append(["=1+2"])
    page = book.create_sheet("Second")
    page.append(["value", "id"])
    page.append([2, 1])
    output = BytesIO()
    book.save(output)
    data = output.getvalue()
    with pytest.raises(ValueError, match="formula"):
        parse(data, "xlsx")
    assert process(job(data, "xlsx", sheet="Second"))["rows"] == [["2", "1"]]


@pytest.mark.parametrize(
    "data,ext",
    [
        (b"", "csv"),
        (b"<html>,a\nx,y", "csv"),
        (b"foo\nbar", "csv"),
        (b"a,b\n1,2,3", "csv"),
        (b"a,a\n1,2", "csv"),
        (b"[]", "json"),
        (b'[{"a":2,"a":1}]', "json"),
        (b'[{"x":[]}]', "json"),
        (b"bad", "xlsx"),
        (b"PK,a\nx,2", "csv"),
    ],
)
def test_bad_uploads(data, ext):
    from zipfile import BadZipFile

    with pytest.raises((ValueError, BadZipFile)):
        parse(data, ext)


def test_replay():
    data = b"name;value\n A;1\nA;1\nB;\n"
    result = process(
        job(
            data,
            steps=[
                {"op": "trim", "key": "name"},
                {"op": "dedupe"},
                {"op": "fill", "key": "value", "value": "2"},
            ],
        )
    )
    assert result["history"] == [[0], [1], [2]]
    assert result["rows"] == [["A", "1"], ["B", "2"]]
    assert process(job(data))["rows"][0][0] == " A"


def test_export():
    data = b"@bad,amount\n =1+1,-2\n"
    csv = base64.b64decode(process(job(data, export="csv"))["file"]).decode("utf-8-sig")
    assert csv == "'@bad,amount\n' =1+1,'-2\n"
    book = openpyxl.load_workbook(
        BytesIO(base64.b64decode(process(job(data, export="xlsx"))["file"]))
    )
    assert book.active["A2"].data_type == "s"


def test_api():
    assert client.get("/api/v1/health").status_code == 200
    response = client.post("/api/v1/analyze", json=job())
    assert response.json()["score"] == 100
    assert response.headers["cache-control"] == "no-store"
    assert (
        client.post(
            "/api/v1/analyze", json=job(), headers={"sec-fetch-site": "cross-site"}
        ).status_code
        == 415
    )
    assert client.post("/api/v1/analyze", json=job(b"broken")).json() == {
        "error": "invalid"
    }
    assert client.post("/api/v1/analyze", json={"ext": "exe"}).status_code == 422


def test_detection():
    values = [str(i) for i in range(30)] + ["2000", ""]
    data = ("value,id\n" + "".join(f"{v},{i}\n" for i, v in enumerate(values))).encode()
    options = job(data, detection={"column": "value"})
    result = process(options)
    assert result == process(options)
    assert result["excluded"] == 1
    assert result["found"][0]["flags"] == [True, True, True]
    assert result["found"][0]["id"] == 30
    assert client.post("/api/v1/analyze", json=options).json() == result


def test_insufficient():
    with pytest.raises(ValueError, match="sample"):
        process(job(detection={"column": "a"}))


def test_limit_and_validation_privacy():
    response = client.post(
        "/api/v1/analyze", json={"data": "sensitive-marker", "ext": "bad"}
    )
    assert response.status_code == 422
    assert "sensitive-marker" not in response.text
    assert (
        client.post(
            "/api/v1/analyze", json={"data": "a" * 2800000, "ext": "csv"}
        ).status_code
        == 413
    )
    with pytest.raises(ValueError, match="limit"):
        parse((",".join(str(i) for i in range(81)) + "\n").encode(), "csv")


def test_unchanged_original_and_partial_cleanup():
    data = b"id;name\n01; Ana\n02;\n"
    original = process(job(data))
    clean = process(
        job(
            data,
            steps=[
                {"op": "trim", "key": "name"},
                {"op": "upper", "key": "name"},
                {"op": "drop"},
            ],
        )
    )
    assert clean["rows"] == [["01", "ANA"]]
    assert clean["history"] == [[0], [0], [1]]
    assert process(job(data)) == original


def test_constant_and_missing_iqr():
    constant = b"x,y\n" + b"1,a\n" * 25
    with pytest.raises(ValueError, match="sample"):
        process(job(constant, detection={"column": "x"}))
    output = process(job(constant + b"5,b\n", detection={"column": "x"}))
    assert output["bounds"] is None
    assert all(not row["flags"][0] for row in output["found"])


@pytest.mark.parametrize(
    ("op", "expected"), [("meanFill", "4.0"), ("medianFill", "2.0")]
)
def test_numeric_fill(op, expected):
    data = b"x,y\n1,A\n2,A\n9,B\n,\n"
    result = process(
        job(
            data,
            steps=[{"op": op, "key": "x"}],
            rules=[{"kind": "range", "column": "x", "low": 1, "high": 3}],
        )
    )
    assert result["rows"][-1][0] == expected
    assert result["history"] == [[3]]
    assert result["replacements"] == [expected]
    assert result["findings"][0]["ids"] == ([2, 3] if op == "meanFill" else [2])


def test_categorical_fill_and_dates():
    data = b"id,date,city\n1,01/02/2024,A\n2,31/02/2024,A\n3,2024-01-01 11:32:01,\n"
    result = process(
        job(
            data,
            steps=[{"op": "modeFill", "key": "city"}, {"op": "isoDate", "key": "date"}],
        )
    )
    assert result["rows"] == [
        ["1", "2024-02-01", "A"],
        ["2", "31/02/2024", "A"],
        ["3", "2024-01-01 11:32:01", "A"],
    ]
    assert result["replacements"] == ["A", None]


@pytest.mark.parametrize(
    ("op", "key"), [("meanFill", "id"), ("modeFill", "city"), ("isoDate", "city")]
)
def test_unsuitable(op, key):
    with pytest.raises(ValueError, match="unsuitable"):
        process(job(b"id,city\n1,A\n2,B\n3,\n", steps=[{"op": op, "key": key}]))


def test_rules_are_separate_from_score():
    data = b"city,price\n A,1\nA,3\nB,oops\n,\n"
    rules = [
        {"kind": "key", "column": "city"},
        {"kind": "allowed", "column": "city", "allowed": ["A"]},
        {"kind": "range", "column": "price", "low": 1, "high": 3},
    ]
    result = client.post("/api/v1/analyze", json=job(data, rules=rules)).json()
    assert result["score"] == process(job(data))["score"]
    assert [r["ids"] for r in result["findings"]] == [[0, 1], [2], [2]]
    assert all(r["checked"] == 3 for r in result["findings"])
    rules[-1]["low"] = 4
    assert (
        client.post("/api/v1/analyze", json={**job(data), "rules": rules}).status_code
        == 422
    )
