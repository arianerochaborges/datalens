"""Encrypted, local PostgreSQL account snapshots for small DataLens installations."""

import argparse
import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path

TABLES = ("users", "credentials", "sessions", "alembic_version", "audit_summaries")


def run(mode: str, archive: Path) -> None:
    database = os.environ["PGDATABASE"]
    if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]{0,62}", database):
        raise ValueError("Set PGDATABASE to a database name")
    key = Path(os.environ["DATALENS_BACKUP_KEY_FILE"])
    info = key.stat()
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_mode & 0o077
        or info.st_size > 1024
        or len(key.read_bytes().split(b"\n")[0].strip()) < 32
    ):
        raise ValueError("Use a private key file with at least 32 random characters")
    # Decrypt and check integrity before starting pg_restore. Never stage plaintext on disk.
    with (
        tempfile.TemporaryDirectory() as home,
        os.fdopen(os.memfd_create("account-snapshot"), "w+b") as plain,
    ):
        gpg = [
            "gpg",
            "--no-options",
            "--homedir",
            home,
            "--batch",
            "--quiet",
            "--pinentry-mode",
            "loopback",
            "--no-symkey-cache",
            "--passphrase-file",
            str(key),
        ]
        if mode == "backup":
            tables = [f"--table=public.{table}" for table in TABLES]
            subprocess.run(
                [
                    "pg_dump",
                    "--no-password",
                    "--format=custom",
                    "--strict-names",
                    "--exclude-table-data=public.sessions",
                    "--exclude-table-data=public.audit_summaries",
                    *tables,
                ],
                stdout=plain,
                check=True,
            )
            plain.seek(0)
            with tempfile.NamedTemporaryFile(dir=archive.parent) as encrypted:
                subprocess.run(
                    [*gpg, "--cipher-algo", "AES256", "--symmetric", "--output", "-"],
                    stdin=plain,
                    stdout=encrypted,
                    check=True,
                )
                os.fsync(encrypted.fileno())
                os.link(encrypted.name, archive)
        elif mode == "restore":
            with archive.open("rb") as source:
                subprocess.run(
                    [*gpg, "--decrypt"], stdin=source, stdout=plain, check=True
                )
            plain.seek(0)
            check = subprocess.run(
                [
                    "psql",
                    "-X",
                    "--no-password",
                    "-Atc",
                    "SELECT count(*) FROM pg_class WHERE relnamespace='public'::regnamespace",
                ],
                capture_output=True,
                check=True,
            )
            if check.stdout.strip() != b"0":
                raise ValueError("Restore requires an empty public schema")
            subprocess.run(
                [
                    "pg_restore",
                    "--no-password",
                    "--no-owner",
                    "--no-privileges",
                    "--single-transaction",
                    "--dbname",
                    database,
                ],
                stdin=plain,
                check=True,
            )
        else:
            raise ValueError("Invalid operation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("backup", "restore"))
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    run(args.mode, args.archive)
