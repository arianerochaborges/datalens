"""Thread-safe sliding windows for one local service process."""

import time
from collections import deque
from collections.abc import Callable
from threading import Lock

from fastapi import Request


def client_key(request: Request) -> str:
    # ASGI peer only. Never parse client-supplied forwarding headers here.
    return request.client.host if request.client else "unknown"


class Window:
    def __init__(
        self,
        capacity: int,
        per_client: int,
        per_account: int | None = None,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.capacity = capacity
        self.per_client = per_client
        self.per_account = per_account
        self.clock = clock
        self.lock = Lock()
        self.events: deque[tuple[float, str, bytes | None]] = deque()

    def admit(self, client: str, account: bytes | None = None) -> bool:
        with self.lock:
            now = self.clock()
            while self.events and self.events[0][0] <= now - 60:
                self.events.popleft()
            if (
                len(self.events) >= self.capacity
                or sum(peer == client for _, peer, _ in self.events) >= self.per_client
            ):
                return False
            if (
                account is not None
                and self.per_account is not None
                and sum(key == account for _, _, key in self.events) >= self.per_account
            ):
                return False
            self.events.append((now, client, account))
            return True
