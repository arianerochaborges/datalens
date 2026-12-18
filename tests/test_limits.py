from concurrent.futures import ThreadPoolExecutor

from fastapi import Request

from backend.limits import Window, client_key


def test_independent_limits_and_expiry():
    now = 1.0
    window = Window(4, 2, 2, lambda: now)
    assert window.admit("a", b"x")
    assert window.admit("a", b"y")
    assert not window.admit("a", b"z")
    assert window.admit("b", b"x")
    assert not window.admit("c", b"x")
    assert window.admit("c", b"z")
    assert not window.admit("d")
    now += 60
    assert window.admit("a", b"x")


def test_parallel_and_peer():
    window = Window(36, 12)
    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(window.admit, ["a"] * 50)) == 12
    assert window.admit("b")
    request = Request(
        {
            "type": "http",
            "client": ("127.0.0.1", 4211),
            "headers": [(b"x-forwarded-for", b"other")],
        }
    )
    assert client_key(request) == "127.0.0.1"
