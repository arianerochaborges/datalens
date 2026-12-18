"""Measure a complete replay through HTTP and an isolated Linux worker's peak RSS."""

import base64
import json
import resource
import statistics
import subprocess
import sys
import time

import httpx
from benchmark_limits import fixture

if __name__ == "__main__":
    payload = {
        "data": base64.b64encode(fixture()).decode(),
        "ext": "csv",
        "sheet": "",
        "preview": False,
        "export": "",
        "steps": [
            {"op": "rename", "key": "metric0", "value": "amount"},
            {"op": "convert", "key": "amount", "value": "number"},
            {"op": "replace", "key": "amount", "match": "42", "value": "-42"},
            {"op": "removeColumn", "key": "metric18", "value": ""},
        ],
        "rules": [{"kind": "key", "column": "metric0", "additional": ["metric1"]}],
    }
    times = []
    with httpx.Client(
        base_url="http://127.0.0.1:4200/api/v1/", timeout=18, trust_env=False
    ) as client:
        for _ in range(3):
            start = time.perf_counter()
            response = client.post("analyze", json=payload)
            times.append(round((time.perf_counter() - start) * 1000))
            response.raise_for_status()
            result = response.json()
            assert len(result["headers"]) == 18 and len(result["history"][2]) == 10
            assert len(result["findings"][0]["ids"]) == 10000
    print("transform", times, "median ms", statistics.median(times))
    worker = subprocess.run(
        [sys.executable, "-m", "backend.worker"],
        env={"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "LANG": "C.UTF-8"},
        input=json.dumps(payload).encode(),
        stdout=subprocess.PIPE,
        check=True,
        timeout=12,
    )
    assert json.loads(worker.stdout)["rows"] == result["rows"]
    print(
        "isolated worker peak MiB",
        round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024, 1),
    )
