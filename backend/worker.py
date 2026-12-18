import base64
import io
import json
import resource
import sys

from .audit import audit, transform
from .conversion import convert
from .imports import cell, check, parse
from .paging import select_page
from .rules import evaluate
from .schemas import (
    Audit,
    DetectionResult,
    ExplorationResult,
    ExportResult,
    Preview,
    TablePage,
)


def process(payload: dict) -> dict:
    df, sheets = parse(
        base64.b64decode(payload["data"], validate=True),
        payload["ext"],
        payload["sheet"],
    )
    names = {key: key for key in df.columns}
    types = {}
    compact = payload.get("compact", False)
    examples = []
    history = []
    replacements = []
    for step in payload["steps"]:
        op, key, value = step["op"], step["key"], step["value"]
        # Keep only the final affected column for the confirmation dialog.
        before = None
        if (
            compact
            and len(history) == len(payload["steps"]) - 1
            and key in df
            and op not in {"dedupe", "drop", "rename"}
        ):
            before = df[key].copy()
        if op in {"rename", "removeColumn", "convert"}:
            check(key in df, "column")
            source = next(k for k, v in names.items() if v == key)
            changed = df.index.tolist()
            if op == "rename":
                check(
                    cell(value).strip() == value
                    and 0 < len(value) <= 100
                    and value not in df
                    and value.isprintable(),
                    "header",
                )
                df = df.rename(columns={key: value})
                names[source] = value
                if key in types:
                    types[value] = types.pop(key)
            elif op == "removeColumn":
                check(len(df.columns) > 1, "lastColumn")
                df = df.drop(columns=[key])
                names[source] = None
                types.pop(key, None)
            else:
                converted = convert(df[key], value)
                if types.get(key) == value and converted.equals(df[key]):
                    changed = []
                df[key] = converted
                types[key] = value
            df.attrs["types"] = types.copy()
        else:
            df, changed = transform(df, step)
        if before is not None:
            examples = [
                dict(
                    id=i,
                    before=before.at[i],
                    after=None if op == "removeColumn" else df.at[i, key],
                )
                for i in changed[:5]
            ]
        history.append(changed)
        replacements.append(
            df.at[changed[0], step["key"]]
            if changed and step["op"].endswith("Fill")
            else None
        )
        check(df.memory_usage(deep=True).sum() < 26000000, "limit")
    if payload.get("page"):
        return select_page(df, **payload["page"])
    if payload.get("exploration"):
        from .exploration import explore

        return explore(df, **payload["exploration"])
    if payload.get("detection"):
        from .anomalies import detect

        return detect(df, **payload["detection"])
    if payload["export"]:
        output = io.BytesIO()
        if payload["export"] == "csv":

            def safe(s: str) -> str:
                return (
                    "'" + s
                    if s.lstrip(" \t\n\r\ufeff").startswith(
                        ("=", "+", "-", "@", "＝", "＋", "－", "＠")
                    )
                    or s.startswith(("\t", "\r", "\n"))
                    else s
                )

            df.map(safe).to_csv(
                output,
                index=False,
                header=list(map(safe, df.columns)),
                encoding="utf-8-sig",
            )
        else:
            import openpyxl

            book = openpyxl.Workbook(write_only=True)
            page = book.create_sheet()

            def literal(s: str):
                item = openpyxl.cell.WriteOnlyCell(page, value=s)
                item.data_type = "s"
                return item

            page.append([literal(v) for v in df.columns])
            for row in df.itertuples(index=False, name=None):
                page.append([literal(v) for v in row])
            book.save(output)
        return {"file": base64.b64encode(output.getvalue()).decode()}
    result = {} if payload["preview"] else audit(df)
    return dict(
        **result,
        sheets=sheets,
        headers=df.columns.tolist(),
        origins=[source for source, label in names.items() if label is not None],
        rows=(df.head(10) if compact or payload["preview"] else df).values.tolist(),
        ids=(df.index[:10] if compact else df.index).tolist(),
        total=len(df),
        examples=examples,
        history=history,
        replacements=replacements,
        findings=evaluate(df, payload.get("rules", []), names),
    )


def validated_result(payload: dict) -> dict:
    schema = Audit
    if payload.get("page"):
        schema = TablePage
    elif payload.get("exploration"):
        schema = ExplorationResult
    elif payload.get("detection"):
        schema = DetectionResult
    elif payload["preview"]:
        schema = Preview
    elif payload["export"]:
        schema = ExportResult
    result = process(payload)
    schema.model_validate(result)
    return result


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_AS, (1500000000, 1500000000))
    resource.setrlimit(resource.RLIMIT_CPU, (9, 10))
    try:
        print(
            json.dumps(
                validated_result(json.load(sys.stdin)),
                allow_nan=False,
                ensure_ascii=False,
            )
        )
    except Exception as error:
        print(
            json.dumps(
                {
                    "error": str(error)
                    if str(error)
                    in {
                        "empty",
                        "formula",
                        "limit",
                        "sample",
                        "unsuitable",
                        "header",
                        "conversion",
                        "lastColumn",
                        "column",
                        "match",
                    }
                    else "invalid"
                }
            )
        )
