import csv
import io
import json
import os
import re
import zipfile

import pandas as pd

MAX_ROWS = int(os.getenv("MAX_ROWS", "10000"))
MAX_COLS = int(os.getenv("MAX_COLS", "80"))
MAX_BYTES = int(os.getenv("MAX_BYTES", "2000000"))


def check(value: object, code: str = "invalid") -> None:
    if not value:
        raise ValueError(code)


CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def cell(value: object) -> str:
    text = "" if value is None else str(value)
    check(len(text) <= 4096 and not CONTROL.search(text))
    return text


def unique(pairs: list) -> dict:
    result = dict(pairs)
    check(len(result) == len(pairs))
    return result


def workbook(data: bytes, sheet: str) -> tuple:
    import openpyxl

    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = archive.infolist()
        check(
            len(files) <= 300 and sum(f.file_size for f in files) <= 16000000, "limit"
        )
        for f in files:
            check(
                not f.filename.lower().endswith((".bin", ".vba"))
                and ".." not in f.filename
            )
            check(f.file_size <= 200 * f.compress_size + 1024, "limit")
    book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, keep_links=False)
    try:
        page = book[sheet] if sheet else book.worksheets[0]
        page.reset_dimensions()
        rows = []
        for row in page.rows:
            check(len(row) <= MAX_COLS and len(rows) <= MAX_ROWS, "limit")
            check(all(c.data_type != "f" for c in row), "formula")
            rows.append([cell(c.value) for c in row])
        check(len(rows) > 1)
        size = len(rows[0])
        check(all(len(r) <= size for r in rows))
        return [r + [""] * (size - len(r)) for r in rows], book.sheetnames
    finally:
        book.close()


def parse(data: bytes, ext: str, sheet: str = "") -> tuple:
    check(0 < len(data) <= MAX_BYTES, "limit")
    sheets = []
    if ext == "xlsx":
        rows, sheets = workbook(data, sheet)
    else:
        check(not data.startswith((b"PK", b"\xd0\xcf")) and b"\x00" not in data)
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            check(ext == "csv")
            text = data.decode("cp1252")
        if ext == "json":
            items = json.loads(
                text,
                object_pairs_hook=unique,
                parse_constant=lambda _: check(False),
                parse_float=str,
                parse_int=str,
            )
            check(
                isinstance(items, list)
                and items
                and all(isinstance(x, dict) for x in items)
            )
            keys = list(dict.fromkeys(k for x in items for k in x))
            check(len(keys) <= MAX_COLS and len(items) <= MAX_ROWS, "limit")
            check(
                all(not isinstance(v, (list, dict)) for x in items for v in x.values())
            )
            rows = [keys] + [[cell(x.get(k)) for k in keys] for x in items]
        else:
            check(not text.lstrip().startswith(("<", "{", "[")))
            first = text.splitlines()[0]
            delim = max(",;\t|", key=first.count)
            check(delim in first)
            check(not CONTROL.search(text))
            rows = []
            for line in csv.reader(
                io.StringIO(text, newline=""), delimiter=delim, strict=True
            ):
                check(len(rows) <= MAX_ROWS and len(line) <= MAX_COLS, "limit")
                check(not rows or len(line) == len(rows[0]))
                check(all(len(v) <= 4096 for v in line))
                rows.append(line)
    check(len(rows) > 1 and rows[0])
    header = rows[0]
    check(
        len(set(header)) == len(header)
        and all(cell(k).strip() and len(k) <= 100 for k in header)
    )
    check(len(header) * len(rows) <= 200000, "limit")
    return pd.DataFrame(rows[1:], columns=header, dtype=object), sheets
