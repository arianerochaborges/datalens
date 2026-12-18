"""Exercise an isolated loopback server with two simultaneous readers per wave."""

import asyncio
import base64
import math
import socket
import statistics
import subprocess
import sys
import time

import httpx
from benchmark_limits import fixture


async def measure(port: int) -> None:
    data = dict(data=base64.b64encode(fixture()).decode(), ext="csv")
    timings: dict[str, list[float]] = {}
    async with httpx.AsyncClient(
        base_url=f"http://127.0.0.1:{port}/api/v1/", trust_env=False, timeout=18
    ) as client:
        for _ in range(100):
            try:
                if (await client.get("demo")).is_success:
                    break
            except httpx.ConnectError:
                pass
            await asyncio.sleep(0.1)
        else:
            raise TimeoutError("Startup failed")
        for compact in (False, True):
            response = await client.post("analyze", json={**data, "compact": compact})
            response.raise_for_status()
            assert len(response.json()["rows"]) == (10 if compact else 10000)
            print("compact", compact, "bytes", len(response.content), flush=True)

        async def read(mode: str) -> None:
            options = (
                {"page": {"offset": 9990}}
                if mode == "page"
                else {"page": {"query": "999", "column": "metric0"}}
                if mode == "filter"
                else {"compact": True}
            )
            start = time.perf_counter()
            response = await client.post("analyze", json={**data, **options})
            elapsed = time.perf_counter() - start
            response.raise_for_status()
            result = response.json()
            assert result["total"] == (10 if mode == "filter" else 10000)
            assert result["ids"] == list(
                range(999, 10000, 1000)
                if mode == "filter"
                else range(9990, 10000)
                if mode == "page"
                else range(10)
            )
            timings.setdefault(mode, []).append(elapsed)

        start = time.perf_counter()
        for i in range(36):
            await asyncio.sleep(max(0, start + 2.5 * i - time.perf_counter()))
            await asyncio.gather(
                read("filter"), read("audit" if i % 3 == 0 else "page")
            )
        print("seconds", round(time.perf_counter() - start, 2))
        for mode, values in timings.items():
            print(
                mode,
                len(values),
                "median/p95/max ms",
                *[
                    round(v * 1000)
                    for v in (
                        statistics.median(values),
                        sorted(values)[math.ceil(0.95 * len(values)) - 1],
                        max(values),
                    )
                ],
            )


if __name__ == "__main__":
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "backend.main:app",
                "--fd",
                str(sock.fileno()),
                "--no-access-log",
            ],
            pass_fds=(sock.fileno(),),
        )
        try:
            asyncio.run(measure(port))
        finally:
            server.terminate()
            server.wait(timeout=20)
