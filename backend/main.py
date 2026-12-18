import asyncio
import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from .auth import install
from .jobs import Exploration as Exploration
from .jobs import Job, execute, fail, limit, root
from .limits import Window, client_key
from .readiness import install_readiness
from .schemas import (
    Audit,
    DetectionResult,
    ExplorationResult,
    ExportResult,
    Failure,
    Preview,
    TablePage,
)

app = FastAPI(title="DataLens", version="1.0.0", redoc_url=None, docs_url=None)
database = install(
    app, os.getenv("DATALENS_DATABASE_URL"), os.getenv("DATALENS_ORIGIN")
)
install_readiness(app, database)
slots = asyncio.Semaphore(2)
calls = Window(60, 54)
account_slots = asyncio.Semaphore(2)
account_calls = Window(60, 36)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    return fail(422, "invalid")


@app.middleware("http")
async def protect(request: Request, call_next):
    async def handle():
        if request.method == "POST":
            if (
                request.headers.get("content-type") != "application/json"
                or request.headers.get("sec-fetch-site") == "cross-site"
            ):
                return fail(415, "invalid")
            size = request.headers.get("content-length", "")
            if (
                not size.isdigit()
                or len(size) > 9
                or (request.url.path.startswith("/api/v1/auth/") and int(size) > 4096)
                or int(size)
                > limit * 4 // 3
                + 50000
                + 7 * min(200000, int(os.getenv("MAX_ROWS", "10000")))
                or "transfer-encoding" in request.headers
            ):
                return fail(413, "limit")
            capacity, budget = (
                (account_slots, account_calls)
                if request.url.path.startswith("/api/v1/auth/")
                else (slots, calls)
            )
            if capacity.locked() or not budget.admit(client_key(request)):
                return fail(429, "busy")
            async with capacity:
                return await asyncio.wait_for(call_next(request), 15)
        return await call_next(request)

    try:
        response = await handle()
    except Exception:
        response = fail(500, "invalid")
    response.headers.update(
        {
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
        }
    )
    return response


@app.get("/api/v1/health")
def health():
    return {"status": "ok"}


@app.post(
    "/api/v1/analyze",
    response_model=TablePage
    | Audit
    | Preview
    | ExplorationResult
    | DetectionResult
    | ExportResult,
    responses={code: {"model": Failure} for code in (408, 413, 415, 422, 429, 500)},
)
async def analyze(job: Job):
    return await run_in_threadpool(execute, job)


@app.get("/api/v1/demo")
def demo():
    return FileResponse(root / "sample-data" / "vendas.csv")


dist = root / "frontend/dist/frontend/browser"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
