"""Validate an existing Docker image with isolated PostgreSQL and local HTTPS."""

import base64
import hashlib
import http.client
import os
import secrets
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import suppress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen


def run(*args: str, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(args, check=True, **kwargs)


def smoke(image: str, work: Path, socket_dir: Path) -> None:
    cert, key = work / "cert.pem", work / "key.pem"
    run(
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
        capture_output=True,
    )
    public_key = run(
        "openssl", "x509", "-in", str(cert), "-pubkey", "-noout", capture_output=True
    ).stdout
    der = run(
        "openssl",
        "pkey",
        "-pubin",
        "-outform",
        "DER",
        input=public_key,
        capture_output=True,
    ).stdout
    pin = base64.b64encode(hashlib.sha256(der).digest()).decode()

    upstream_port = 0

    class Relay(BaseHTTPRequestHandler):
        def relay(self) -> None:
            upstream = http.client.HTTPConnection(
                "127.0.0.1", upstream_port, timeout=20
            )
            try:
                # Forward same-origin credentials and replace forwarding headers.
                allowed = {
                    "host",
                    "content-type",
                    "cookie",
                    "origin",
                    "x-datalens",
                    "x-csrf",
                    "sec-fetch-site",
                }
                headers = {
                    name: value
                    for name, value in self.headers.items()
                    if name.lower() in allowed
                }
                headers["X-Forwarded-For"] = self.client_address[0]
                headers["X-Forwarded-Proto"] = "https"
                size = int(self.headers.get("Content-Length", "0"))
                payload = self.rfile.read(size) if size else None
                upstream.request(self.command, self.path, payload, headers)
                result = upstream.getresponse()
                body = result.read()
            except (OSError, http.client.HTTPException):
                with suppress(OSError):
                    self.send_error(502)
                return
            finally:
                upstream.close()

            # Chromium may cancel requests during a full page navigation.
            with suppress(OSError):
                self.send_response(result.status)
                for name, value in result.getheaders():
                    if name.lower() not in {
                        "connection",
                        "transfer-encoding",
                        "content-length",
                    }:
                        self.send_header(name, value)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        do_GET = relay
        do_POST = relay

        def log_message(self, *_args) -> None:
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Relay) as proxy:
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(cert, key)
        proxy.socket = tls.wrap_socket(proxy.socket, server_side=True)
        verify = ssl.create_default_context(cafile=str(cert))
        origin = f"https://localhost:{proxy.server_port}"
        environment = os.environ | {
            "DATALENS_ORIGIN": origin,
            "DATALENS_DATABASE_URL": "postgresql+psycopg://datalens_test@/postgres?host=/pg",
        }
        container = run(
            "docker",
            "run",
            "--rm",
            "-d",
            "--read-only",
            "--tmpfs",
            "/tmp:size=64m",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "-p",
            "127.0.0.1::4200",
            "-v",
            f"{socket_dir}:/pg:ro",
            "-e",
            "DATALENS_DATABASE_URL",
            "-e",
            "DATALENS_ORIGIN",
            "-e",
            "PGPASSWORD",
            image,
            env=environment,
            capture_output=True,
            text=True,
        ).stdout.strip()
        try:
            address = run(
                "docker", "port", container, "4200/tcp", capture_output=True, text=True
            ).stdout.strip()
            upstream_port = int(address.rsplit(":", 1)[1])
            thread = threading.Thread(target=proxy.serve_forever, daemon=True)
            thread.start()
            try:
                for _ in range(30):
                    try:
                        with urlopen(
                            origin + "/api/v1/health", context=verify, timeout=3
                        ):
                            break
                    except OSError:
                        time.sleep(0.5)
                else:
                    raise RuntimeError("The container did not become live")
                try:
                    with urlopen(origin + "/api/v1/ready", context=verify, timeout=8):
                        raise AssertionError("An unmigrated database was marked ready")
                except HTTPError as error:
                    assert error.code == 503
                    error.close()

                run(
                    "docker",
                    "exec",
                    container,
                    "python",
                    "-m",
                    "alembic",
                    "-c",
                    "backend/alembic.ini",
                    "upgrade",
                    "head",
                )
                with urlopen(
                    origin + "/api/v1/ready", context=verify, timeout=8
                ) as response:
                    assert response.status == 200
                print(
                    "Container readiness recovered after PostgreSQL migration",
                    flush=True,
                )
                run(
                    sys.executable,
                    "tests/account_browser.py",
                    env=os.environ
                    | {
                        "BASE_URL": origin,
                        "DATALENS_TEST_TLS_PIN": pin,
                    },
                )
            finally:
                proxy.shutdown()
                thread.join()
        finally:
            run("docker", "stop", container, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    with (
        tempfile.TemporaryDirectory(prefix="dl-account-private-") as directory,
        tempfile.TemporaryDirectory(prefix="dl-account-socket-") as socket_name,
    ):
        work, socket_dir = Path(directory), Path(socket_name)
        socket_dir.chmod(0o755)
        data = work / "data"
        password_file = work / "pg-password"
        password = secrets.token_urlsafe(32)
        password_file.write_text(password + "\n")
        os.environ["PGPASSWORD"] = password
        run(
            "initdb",
            "-D",
            str(data),
            "--username=datalens_test",
            "--locale=C",
            "-E",
            "UTF8",
            "--auth=scram-sha-256",
            f"--pwfile={password_file}",
            stdout=subprocess.DEVNULL,
        )
        run(
            "pg_ctl",
            "-D",
            str(data),
            "-l",
            str(work / "pg-log"),
            "-o",
            f"-k {socket_dir} -h '' -c log_min_error_statement=panic",
            "-w",
            "start",
        )
        try:
            smoke(sys.argv[1], work, socket_dir)
        finally:
            run("pg_ctl", "-D", str(data), "-w", "stop")
