from typing import Annotated, Literal, Self

from pydantic import BaseModel, Field, model_validator


def check(condition: object) -> None:
    if not condition:
        raise ValueError("rule")


class Rule(BaseModel):
    column: str = Field(min_length=1, max_length=100)
    kind: Literal["range", "allowed", "key"]
    additional: list[str] = Field(default_factory=list, max_length=4)
    low: float | None = Field(default=None, ge=-1e100, le=1e100)
    high: float | None = Field(default=None, ge=-1e100, le=1e100)
    allowed: list[str] = Field(default_factory=list, max_length=50)

    @model_validator(mode="after")
    def validate_rule(self) -> Self:
        names = [self.column, *self.additional]
        check(not self.additional or self.kind == "key")
        check(
            len(set(names)) == len(names)
            and all(name.strip() and len(name) <= 100 for name in names)
        )
        if self.kind == "range":
            check(
                self.low is not None and self.high is not None and self.low <= self.high
            )
        if self.kind == "allowed":
            check(
                self.allowed
                and all(0 < len(v) <= 120 and v.strip() == v for v in self.allowed)
            )
        return self


class Finding(BaseModel):
    labels: list[str]
    active: bool
    rule: Rule
    ids: list[int]
    checked: int


class PageQuery(BaseModel):
    offset: int = Field(default=0, ge=0, le=200000, strict=True)
    limit: int = Field(default=10, ge=1, le=100, strict=True)
    query: str = Field(default="", max_length=160)
    column: str | None = Field(default=None, min_length=1, max_length=100)
    ids: list[Annotated[int, Field(ge=0, lt=200000, strict=True)]] | None = Field(
        default=None, max_length=200000
    )


class TablePage(BaseModel):
    headers: list[str]
    rows: list[list[str]]
    ids: list[int]
    total: int
    offset: int
    limit: int


class ChangeExample(BaseModel):
    id: int
    before: str
    after: str | None


class Preview(BaseModel):
    total: int
    examples: list[ChangeExample]
    sheets: list[str]
    headers: list[str]
    origins: list[str]
    rows: list[list[str]]
    ids: list[int]
    history: list[list[int]]
    replacements: list[str | None]
    findings: list[Finding]


class Issues(BaseModel):
    missing: list[int]
    spaces: list[int]
    invalid: list[int]


class Column(BaseModel):
    explicit: bool
    name: str
    kind: str
    count: int
    unique: int
    top: list[tuple[str, int]]
    stats: dict[str, float]
    issues: Issues


class Audit(Preview):
    columns: list[Column]
    duplicates: list[int]
    totals: dict[str, int]
    score: float
    dimensions: tuple[float, float, float | None, float | None]


class Bin(BaseModel):
    low: float
    high: float
    ids: list[int]


class Correlation(BaseModel):
    n: int
    r: float | None


class Pair(BaseModel):
    names: list[str]
    matrix: list[list[Correlation]]
    x: list[float]
    y: list[float]
    ids: list[int]


class Month(BaseModel):
    month: str
    mean: float
    ids: list[int]


class ExplorationResult(BaseModel):
    stats: dict[str, float]
    mode: float | None
    whiskers: tuple[float, float]
    outliers: list[int]
    bins: list[Bin]
    column: str
    used: int
    excluded: int
    central: bool
    requested: int
    pair: Pair | None = None
    calendar: str | None = None
    months: list[Month] | None = None


class Candidate(BaseModel):
    id: int
    value: float
    z: float
    score: float
    flags: tuple[bool, bool, bool]


class DetectionResult(BaseModel):
    column: str
    used: int
    excluded: int
    bounds: tuple[float, float] | None
    found: list[Candidate]
    factor: float
    z: float
    contamination: float


class ExportResult(BaseModel):
    file: str


class Failure(BaseModel):
    error: str
