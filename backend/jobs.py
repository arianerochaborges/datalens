"""Validated analysis jobs shared by public reads and opt-in summaries."""

import os
import subprocess
import sys
from pathlib import Path
from typing import Literal

from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field, model_validator

from .schemas import PageQuery, Rule

limit = int(os.getenv("MAX_BYTES", "2000000"))
root = Path(__file__).resolve().parent.parent


class Step(BaseModel):
    op: Literal[
        "dedupe",
        "drop",
        "trim",
        "upper",
        "lower",
        "fill",
        "meanFill",
        "medianFill",
        "modeFill",
        "isoDate",
        "rename",
        "removeColumn",
        "replace",
        "convert",
    ]
    match: str = Field(default="", max_length=4096)
    key: str = Field(default="", max_length=100)
    value: str = Field(default="", max_length=120)


class Detection(BaseModel):
    column: str = Field(max_length=100)
    factor: float = Field(default=1.5, ge=0.5, le=5)
    z: float = Field(default=3, ge=1, le=6)
    contamination: float = Field(default=0.01, ge=0.001, le=0.2)


class Exploration(BaseModel):
    column: str = Field(min_length=1, max_length=100)
    bins: int = Field(default=12, ge=2, le=50, strict=True)
    central: bool = False
    other: str | None = Field(default=None, max_length=100)
    calendar: str | None = Field(default=None, max_length=100)


class Job(BaseModel):
    page: PageQuery | None = None
    compact: bool = False
    rules: list[Rule] = Field(default_factory=list, max_length=12)
    exploration: Exploration | None = None
    detection: Detection | None = None
    data: str = Field(max_length=4 * ((limit + 2) // 3))
    ext: Literal["csv", "xlsx", "json"]
    sheet: str = Field(default="", max_length=100)
    steps: list[Step] = Field(default_factory=list, max_length=25)
    preview: bool = False
    export: Literal["", "csv", "xlsx"] = ""

    @model_validator(mode="after")
    def validate_mode(self):
        if (
            sum(
                bool(mode)
                for mode in (
                    self.page,
                    self.detection,
                    self.exploration,
                    self.preview,
                    self.export,
                )
            )
            > 1
        ):
            raise ValueError("conflicting modes")
        return self


def fail(code: int, message: str):
    return JSONResponse({"error": message}, status_code=code)


def execute(job: Job) -> Response:
    try:
        output = subprocess.run(
            [sys.executable, "-m", "backend.worker"],
            input=job.model_dump_json().encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=12,
            env={
                "OPENBLAS_NUM_THREADS": "1",
                "OMP_NUM_THREADS": "1",
                "LANG": "C.UTF-8",
                **{
                    k: os.environ[k]
                    for k in ("MAX_ROWS", "MAX_COLS", "MAX_BYTES")
                    if k in os.environ
                },
            },
            cwd=root,
        )
        if output.returncode or len(output.stdout) > 32000000:
            return fail(413, "limit")
        return Response(
            output.stdout,
            status_code=422 if output.stdout.startswith(b'{"error":') else 200,
            media_type="application/json",
        )
    except subprocess.TimeoutExpired:
        return fail(408, "limit")
