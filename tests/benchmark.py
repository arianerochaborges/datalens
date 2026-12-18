"""Small local measurement, not a production load test."""

import base64
import statistics
import time
from pathlib import Path

import httpx

data = base64.b64encode(Path("sample-data/vendas.csv").read_bytes()).decode()
with httpx.Client(
    base_url="http://127.0.0.1:4200/api/v1/", timeout=16, trust_env=False
) as client:
    for mode, options in [
        ("audit", {}),
        ("detection", {"detection": {"column": "Valor"}}),
    ]:
        durations = []
        for _ in range(3):
            start = time.perf_counter()
            response = client.post(
                "analyze", json={"ext": "csv", "data": data, **options}
            )
            response.raise_for_status()
            durations.append(round((time.perf_counter() - start) * 1000))
        result = response.json()
        print(mode, durations, "median ms", statistics.median(durations))
        if mode == "audit":
            print(result["score"], result["totals"], len(result["duplicates"]))
        else:
            print(result["used"], result["excluded"], len(result["found"]))
