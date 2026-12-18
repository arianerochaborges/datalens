"""Exercise HTTPS and the trusted proxy boundary on ephemeral loopback ports."""

import http.client
import json
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def exercise(work: Path) -> None:
    cert, key = work / "cert.pem", work / "key.pem"
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-subj",
            "/CN=localhost",
            "-addext",
            "subjectAltName=DNS:localhost",
            "-keyout",
            str(key),
            "-out",
            str(cert),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    verify = ssl.create_default_context(cafile=str(cert))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        with subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "backend.main:app",
                "--fd",
                str(listener.fileno()),
                "--proxy-headers",
                "--forwarded-allow-ips",
                "127.0.0.1",
                "--no-access-log",
            ],
            pass_fds=(listener.fileno(),),
        ) as backend:
            try:
                verify_proxy(port, tls, verify)
            finally:
                backend.terminate()


def verify_proxy(port: int, tls: ssl.SSLContext, verify: ssl.SSLContext) -> None:
    def direct(path: str, source: str) -> tuple[int, bytes]:
        with_connection = http.client.HTTPConnection(
            "127.0.0.1", port, timeout=4, source_address=(source, 0)
        )
        try:
            with_connection.request(
                "POST" if path.endswith("analyze") else "GET",
                path,
                b"{}",
                {"Content-Type": "application/json", "X-Forwarded-For": "127.0.0.2"},
            )
            result = with_connection.getresponse()
            return result.status, result.read()
        finally:
            with_connection.close()

    for _ in range(80):
        try:
            if direct("/api/v1/health", "127.0.0.4")[0] == 200:
                break
        except OSError:
            pass
        time.sleep(0.1)
    else:
        raise RuntimeError("Backend did not become ready")

    class Relay(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            upstream = http.client.HTTPConnection("127.0.0.1", port, timeout=8)
            try:
                # Local test relay overwrites forwarding headers using its socket peer.
                upstream.request(
                    "POST",
                    self.path,
                    self.rfile.read(int(self.headers["Content-Length"])),
                    {
                        "Content-Type": "application/json",
                        "X-Forwarded-For": self.client_address[0],
                        "X-Forwarded-Proto": "https",
                    },
                )
                result = upstream.getresponse()
                body = result.read()
                self.send_response(result.status)
                self.send_header("Content-Type", result.headers["content-type"])
                self.send_header("Cache-Control", result.headers["cache-control"])
                self.end_headers()
                self.wfile.write(body)
            finally:
                upstream.close()

        def log_message(self, *_args) -> None:
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Relay) as proxy:
        proxy.socket = tls.wrap_socket(proxy.socket, server_side=True)
        thread = threading.Thread(target=proxy.serve_forever, daemon=True)
        thread.start()

        def request(source: str, spoofed: str, body: dict) -> int:
            connection = http.client.HTTPSConnection(
                "localhost",
                proxy.server_port,
                timeout=10,
                source_address=(source, 0),
                context=verify,
            )
            try:
                connection.request(
                    "POST",
                    "/api/v1/analyze",
                    json.dumps(body),
                    {"Content-Type": "application/json", "X-Forwarded-For": spoofed},
                )
                result = connection.getresponse()
                assert result.headers["Cache-Control"] == "no-store"
                result.read()
                return result.status
            finally:
                connection.close()

        try:
            for i in range(54):
                assert request("127.0.0.2", f"192.0.2.{i + 1}", {}) == 422
            assert request("127.0.0.2", "192.0.2.100", {}) == 429
            assert (
                request(
                    "127.0.0.3",
                    "127.0.0.2",
                    {
                        "data": "YSxiCjEsMgo=",
                        "ext": "csv",
                        "compact": True,
                    },
                )
                == 200
            )
            # A peer outside the allowlist cannot claim the exhausted client's IP.
            assert direct("/api/v1/analyze", "127.0.0.4")[0] == 422
            for _ in range(4):
                assert request("127.0.0.3", "192.0.2.100", {}) == 422
            assert request("127.0.0.5", "192.0.2.101", {}) == 429
        finally:
            proxy.shutdown()
            thread.join()
    print("HTTPS, independent client limits and shared capacity verified")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="dl-proxy-") as folder:
        exercise(Path(folder))
