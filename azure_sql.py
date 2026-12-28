"""
azure_sql.py - everything that talks to Azure SQL Database.

It knows nothing about web pages, so migrate.py, app.py and your own
scripts can all use it.

What this file teaches (DP-900, "Relational data on Azure"):
  1. Connecting to a PaaS database with Microsoft Entra ID (no password)
  2. Handling a serverless database that is waking up (auto-pause)
  3. Running T-SQL scripts that contain GO batch separators
  4. Least privilege: borrowing a role's permissions with EXECUTE AS
"""

import os
import re
import time
from contextlib import closing
from pathlib import Path

import mssql_python
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

HERE = Path(__file__).parent
SQL_DIR = HERE / "sql"

DEMO_USERS = ("demo_reader", "demo_clerk")


def get_settings() -> dict:
    """Return the server and database names, failing early with a clear message."""
    override = os.getenv("AZURE_SQL_CONNECTION_STRING", "").strip()
    if override:
        return {"connection_string": override, "server": "(custom connection string)", "database": ""}

    server = os.getenv("AZURE_SQL_SERVER", "").strip()
    database = os.getenv("AZURE_SQL_DATABASE", "").strip()
    missing = [name for name, value in (("AZURE_SQL_SERVER", server), ("AZURE_SQL_DATABASE", database))
               if not value]
    if missing:
        raise RuntimeError(f"Missing settings: {', '.join(missing)}. "
                           "Copy .env.example to .env and fill in your values (see step 5).")
    if not server.endswith(".database.windows.net"):
        server += ".database.windows.net"
    return {"server": server, "database": database}


def connection_string(settings: dict) -> str:
    """Build a passwordless Azure SQL connection string."""
    if settings.get("connection_string"):
        return settings["connection_string"]
    return (f"Server=tcp:{settings['server']},1433;"
            f"Database={settings['database']};"
            "Encrypt=yes;TrustServerCertificate=no")


_credential = None


def _token_provider():
    """Get one shared Microsoft Entra ID credential."""
    global _credential
    if _credential is None:
        _credential = DefaultAzureCredential(exclude_interactive_browser_credential=True)
    return _credential


WAKING_UP = ("40613", "not currently available", "40501", "service is currently busy")


def connect(autocommit: bool = True, attempts: int = 6, wait_seconds: int = 10):
    """Connect and retry while a serverless database resumes."""
    settings = get_settings()
    kwargs = {} if settings.get("connection_string") else {"token_provider": _token_provider()}
    for attempt in range(1, attempts + 1):
        try:
            return mssql_python.connect(connection_string(settings), autocommit=autocommit, **kwargs)
        except mssql_python.Error as exc:
            if attempt < attempts and any(sign in str(exc) for sign in WAKING_UP):
                time.sleep(wait_seconds)
                continue
            raise
    raise RuntimeError("unreachable")


def split_batches(script: str) -> list[str]:
    """Split a T-SQL script on lines that contain only GO."""
    batches = re.split(r"^\s*GO\s*;?\s*$", script, flags=re.I | re.M)
    has_code = lambda b: any(line.strip() and not line.strip().startswith("--") for line in b.splitlines())
    return [b.strip() for b in batches if has_code(b)]


def run_script(conn, name: str) -> int:
    """Run sql/<name> batch by batch."""
    batches = split_batches((SQL_DIR / name).read_text(encoding="utf-8"))
    with closing(conn.cursor()) as cur:
        for batch in batches:
            cur.execute(batch)
    return len(batches)


def _results(cur) -> tuple[list[str], list[tuple]]:
    """Return columns and rows from the last result set."""
    columns, rows = [], []
    while True:
        if cur.description:
            columns = [d[0] for d in cur.description]
            rows = [tuple(r) for r in cur.fetchall()]
        if not cur.nextset():
            return columns, rows


def run_query(conn, sql: str, params: tuple = ()) -> tuple[list[str], list[tuple]]:
    """Run SQL as the database admin."""
    with closing(conn.cursor()) as cur:
        cur.execute(sql, params)
        return _results(cur)


def run_as(conn, user: str, sql: str, params: tuple = ()) -> tuple[list[str], list[tuple]]:
    """Run SQL using another user's permissions, then switch back."""
    if user not in DEMO_USERS:
        raise ValueError(f"Unknown demo user: {user}")
    with closing(conn.cursor()) as cur:
        cur.execute("SET NOCOUNT ON; DECLARE @cookie VARBINARY(8000); "
                    f"EXECUTE AS USER = '{user}' WITH COOKIE INTO @cookie; SELECT @cookie;")
        cookie = cur.fetchone()[0]
        try:
            cur.execute(sql, params)
            return _results(cur)
        finally:
            cur.execute("DECLARE @cookie VARBINARY(8000) = ?; REVERT WITH COOKIE = @cookie;", (cookie,))


def load_queries() -> dict[str, str]:
    """Split queries.sql into {title: sql}."""
    text = (SQL_DIR / "queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- name:\s*(.+)$", text, flags=re.M)
    return {title.strip(): sql.strip() for title, sql in zip(parts[1::2], parts[2::2])}


def enrol(conn, email: str, batch_code: str, amount_inr: int, as_user: str = "demo_clerk"):
    """Call the stored procedure as a clerk."""
    return run_as(conn, as_user, "EXEC dbo.usp_enrol_student @email = ?, @batch_code = ?, @amount_inr = ?",
                  (email, batch_code, amount_inr))


def friendly_error(exc: Exception) -> str:
    text = str(exc)
    ip = re.search(r"IP address '([\d.]+)'", text)
    if "is not allowed to access the server" in text or "40615" in text:
        where = f" ({ip.group(1)})" if ip else ""
        return (f"The server firewall blocked your laptop's IP address{where}. Portal → SQL server → "
                "Networking → Add your client IPv4 address → Save, wait a minute, then try again.")
    if any(sign in text for sign in WAKING_UP):
        return "The database is paused and still waking up. Wait a minute and try again."
    if "DefaultAzureCredential" in text or "CredentialUnavailable" in text or "az login" in text:
        return "Couldn't get a sign-in token. Run `az login` in the terminal, then restart the app."
    if "Login failed" in text or "18456" in text:
        return ("Login failed. The account used in `az login` must be the server's Microsoft Entra admin. "
                "Check the SQL server's Microsoft Entra ID settings and `az account show`.")
    if "Cannot open database" in text or "4060" in text:
        return "That database doesn't exist on this server. Check AZURE_SQL_DATABASE in .env."
    if "No such host" in text or "server was not found" in text or "getaddrinfo" in text:
        return "Server not found. Check AZURE_SQL_SERVER in .env."
    if "permission was denied" in text:
        return f"Permission denied, as the role intends: {text.split('[SQL Server]')[-1].strip()}"
    if "revert" in text.lower() or "cookie" in text.lower():
        return "Refused: typed SQL can't switch back to the admin's rights. That's the point of the cookie."
    return f"Error: {text.split('[SQL Server]')[-1].strip()}"
