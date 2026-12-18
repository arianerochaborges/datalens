"""Exercise real worker isolation and admission limits without external traffic."""

import asyncio
import base64

import httpx

from backend.main import app


def test_parallel_analysis_and_recovery():
    async def trial():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:

            async def send(label):
                data = base64.b64encode(f"code,value\n{label},1\n".encode()).decode()
                return await client.post(
                    "/api/v1/analyze",
                    json={
                        "ext": "csv",
                        "data": data,
                        "steps": [{"op": "rename", "key": "value", "value": label}],
                    },
                )

            labels = ["alpha", "beta", "gamma"]
            jobs = await asyncio.gather(*(send(label) for label in labels))
            assert sorted(r.status_code for r in jobs) == [200, 200, 429]
            for label, response in zip(labels, jobs, strict=True):
                if response.status_code == 429:
                    assert response.json() == {"error": "busy"}
                    continue
                result = response.json()
                assert result["headers"] == ["code", label]
                assert result["rows"] == [[label, "1"]]
            retry = await send("retry")
            assert retry.status_code == 200
            assert retry.json()["rows"] == [["retry", "1"]]

    asyncio.run(trial())
