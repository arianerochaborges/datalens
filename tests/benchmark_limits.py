"""Measure sequential requests near the default row and cell ceilings."""

import base64
import statistics
import time

import httpx


def fixture():
    header = ",".join(f"metric{i}" for i in range(19))
    records = [",".join(str((i + j) % 1000) for j in range(19)) for i in range(10000)]
    return ("\n".join([header, *records]) + "\n").encode()


if __name__ == "__main__":
    data = fixture()
    print(len(data), "bytes", flush=True)
    with httpx.Client(
        base_url="http://127.0.0.1:4200/api/v1/", timeout=18, trust_env=False
    ) as client:
        for mode, options in [
            ("preview", {"preview": True}),
            ("audit", {}),
            ("explore", {"exploration": {"column": "metric0", "other": "metric1"}}),
        ]:
            elapsed = []
            for _ in range(3):
                start = time.perf_counter()
                response = client.post(
                    "analyze",
                    json={
                        "data": base64.b64encode(data).decode(),
                        "ext": "csv",
                        **options,
                    },
                )
                elapsed.append(round((time.perf_counter() - start) * 1000))
                response.raise_for_status()
                result = response.json()
                if mode == "explore":
                    assert (
                        result["used"] == 10000 and len(result["pair"]["matrix"]) == 10
                    )
                else:
                    assert len(result["ids"]) == 10000
                    if mode == "audit":
                        assert len(result["duplicates"]) == 9000
            print(mode, elapsed, "median ms", statistics.median(elapsed), flush=True)
