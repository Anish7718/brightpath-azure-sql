"""
azure_sql.py - everything that talks to Azure SQL Database.

It knows nothing about web pages, so migrate.py, app.py and your own
scripts can all use it.

What this file teaches (DP-900, "Relational data on Azure"):
  1. Connecting to a PaaS database with Microsoft Entra ID
  2. Handling a serverless database that is waking up (auto-pause)
  3. Running T-SQL scripts that contain GO batch separators
  4. Least privilege: borrowing a role's permissions with EXECUTE AS
  5. Supporting local and Streamlit Cloud authentication
"""

import os
import re
import time
from contextlib import closing
from pathlib import Path

import mssql_python

from azure.identity import (
    DefaultAzureCredential,
    ClientSecretCredential,
)

from dotenv import load_dotenv

load_dotenv()

HERE = Path(__file__).parent
SQL_DIR = HERE / "sql"

DEMO_USERS = ("demo_reader", "demo_clerk")


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

def get_config_value(name: str, default: str = "") -> str:
    """
    Read configuration from environment variables first,
    then from Streamlit Cloud secrets.
    """

    value = os.getenv(name, "").strip()

    if value:
        return value

    try:
        import streamlit as st

        value = str(st.secrets.get(name, default)).strip()
        return value

    except Exception:
        return default


def get_settings() -> dict:
    """Return Azure SQL server and database configuration."""

    override = get_config_value("AZURE_SQL_CONNECTION_STRING")

    if override:
        return {
            "connection_string": override,
            "server": "(custom connection string)",
            "database": "",
        }

    server = get_config_value("AZURE_SQL_SERVER")
    database = get_config_value("AZURE_SQL_DATABASE")

    missing = [
        name
        for name, value in (
            ("AZURE_SQL_SERVER", server),
            ("AZURE_SQL_DATABASE", database),
        )
        if not value
    ]

    if missing:
        raise RuntimeError(
            f"Missing settings: {', '.join(missing)}. "
            "Configure environment variables or Streamlit secrets."
        )

    if not server.endswith(".database.windows.net"):
        server += ".database.windows.net"

    return {
        "server": server,
        "database": database,
    }


# ---------------------------------------------------------
# CONNECTION STRING
# ---------------------------------------------------------

def connection_string(settings: dict) -> str:
    """Build a passwordless Azure SQL connection string."""

    if settings.get("connection_string"):
        return settings["connection_string"]

    return (
        f"Server=tcp:{settings['server']},1433;"
        f"Database={settings['database']};"
        "Encrypt=yes;"
        "TrustServerCertificate=no"
    )


# ---------------------------------------------------------
# MICROSOFT ENTRA AUTHENTICATION
# ---------------------------------------------------------

_credential = None


def _token_provider():
    """
    Get one shared Microsoft Entra ID credential.

    Streamlit Cloud:
        ClientSecretCredential

    Local Windows:
        DefaultAzureCredential
    """

    global _credential

    if _credential is None:

        tenant_id = get_config_value("AZURE_TENANT_ID")
        client_id = get_config_value("AZURE_CLIENT_ID")
        client_secret = get_config_value("AZURE_CLIENT_SECRET")

        # Cloud authentication using App Registration
        if tenant_id and client_id and client_secret:

            _credential = ClientSecretCredential(
                tenant_id=tenant_id,
                client_id=client_id,
                client_secret=client_secret,
            )

        # Prevent incomplete credentials from silently
        # falling back to local authentication.
        elif tenant_id or client_id or client_secret:

            raise RuntimeError(
                "Incomplete Azure App Registration credentials. "
                "Configure AZURE_TENANT_ID, AZURE_CLIENT_ID "
                "and AZURE_CLIENT_SECRET."
            )

        # Local authentication using Azure CLI
        else:

            _credential = DefaultAzureCredential(
                exclude_interactive_browser_credential=True
            )

    return _credential


# ---------------------------------------------------------
# SERVERLESS DATABASE HANDLING
# ---------------------------------------------------------

WAKING_UP = (
    "40613",
    "not currently available",
    "40501",
    "service is currently busy",
)


def connect(
    autocommit: bool = True,
    attempts: int = 6,
    wait_seconds: int = 10,
):
    """Connect and retry while a serverless database resumes."""

    settings = get_settings()

    kwargs = (
        {}
        if settings.get("connection_string")
        else {"token_provider": _token_provider()}
    )

    for attempt in range(1, attempts + 1):

        try:

            return mssql_python.connect(
                connection_string(settings),
                autocommit=autocommit,
                **kwargs,
            )

        except mssql_python.Error as exc:

            if (
                attempt < attempts
                and any(sign in str(exc) for sign in WAKING_UP)
            ):

                time.sleep(wait_seconds)
                continue

            raise

    raise RuntimeError("unreachable")


# ---------------------------------------------------------
# SQL SCRIPT EXECUTION
# ---------------------------------------------------------

def split_batches(script: str) -> list[str]:
    """Split a T-SQL script on lines that contain only GO."""

    batches = re.split(
        r"^\s*GO\s*;?\s*$",
        script,
        flags=re.I | re.M,
    )

    has_code = lambda b: any(
        line.strip()
        and not line.strip().startswith("--")
        for line in b.splitlines()
    )

    return [
        b.strip()
        for b in batches
        if has_code(b)
    ]


def run_script(conn, name: str) -> int:
    """Run sql/<name> batch by batch."""

    batches = split_batches(
        (SQL_DIR / name).read_text(encoding="utf-8")
    )

    with closing(conn.cursor()) as cur:

        for batch in batches:
            cur.execute(batch)

    return len(batches)


# ---------------------------------------------------------
# QUERY RESULTS
# ---------------------------------------------------------

def _results(cur) -> tuple[list[str], list[tuple]]:
    """Return columns and rows from the last result set."""

    columns, rows = [], []

    while True:

        if cur.description:

            columns = [
                d[0]
                for d in cur.description
            ]

            rows = [
                tuple(r)
                for r in cur.fetchall()
            ]

        if not cur.nextset():
            return columns, rows


def run_query(
    conn,
    sql: str,
    params: tuple = (),
) -> tuple[list[str], list[tuple]]:
    """Run SQL as the database admin."""

    with closing(conn.cursor()) as cur:

        cur.execute(sql, params)

        return _results(cur)


# ---------------------------------------------------------
# ROLE-BASED EXECUTION
# ---------------------------------------------------------

def run_as(
    conn,
    user: str,
    sql: str,
    params: tuple = (),
) -> tuple[list[str], list[tuple]]:
    """Run SQL using another user's permissions, then switch back."""

    if user not in DEMO_USERS:
        raise ValueError(f"Unknown demo user: {user}")

    with closing(conn.cursor()) as cur:

        cur.execute(
            "SET NOCOUNT ON; "
            "DECLARE @cookie VARBINARY(8000); "
            f"EXECUTE AS USER = '{user}' "
            "WITH COOKIE INTO @cookie; "
            "SELECT @cookie;"
        )

        cookie = cur.fetchone()[0]

        try:

            cur.execute(sql, params)

            return _results(cur)

        finally:

            cur.execute(
                "DECLARE @cookie VARBINARY(8000) = ?; "
                "REVERT WITH COOKIE = @cookie;",
                (cookie,),
            )


# ---------------------------------------------------------
# NAMED SQL QUERIES
# ---------------------------------------------------------

def load_queries() -> dict[str, str]:
    """Split queries.sql into {title: sql}."""

    text = (
        SQL_DIR / "queries.sql"
    ).read_text(encoding="utf-8")

    parts = re.split(
        r"^-- name:\s*(.+)$",
        text,
        flags=re.M,
    )

    return {
        title.strip(): sql.strip()
        for title, sql in zip(
            parts[1::2],
            parts[2::2],
        )
    }


# ---------------------------------------------------------
# STORED PROCEDURE
# ---------------------------------------------------------

def enrol(
    conn,
    email: str,
    batch_code: str,
    amount_inr: int,
    as_user: str = "demo_clerk",
):
    """Call the stored procedure as a clerk."""

    return run_as(
        conn,
        as_user,
        (
            "EXEC dbo.usp_enrol_student "
            "@email = ?, "
            "@batch_code = ?, "
            "@amount_inr = ?"
        ),
        (
            email,
            batch_code,
            amount_inr,
        ),
    )


# ---------------------------------------------------------
# USER-FRIENDLY ERRORS
# ---------------------------------------------------------

def friendly_error(exc: Exception) -> str:

    text = str(exc)

    ip = re.search(
        r"IP address '([\d.]+)'",
        text,
    )

    if (
        "is not allowed to access the server" in text
        or "40615" in text
    ):

        where = (
            f" ({ip.group(1)})"
            if ip
            else ""
        )

        return (
            "The server firewall blocked the connection"
            f"{where}. Portal → SQL server → Networking → "
            "check the firewall configuration."
        )

    if any(sign in text for sign in WAKING_UP):

        return (
            "The database is paused and still waking up. "
            "Wait a minute and try again."
        )

    if any(
        sign in text
        for sign in (
            "DefaultAzureCredential",
            "CredentialUnavailable",
            "ClientSecretCredential",
            "Authentication failed",
            "AADSTS",
            "az login",
        )
    ):

        return (
            "Microsoft Entra authentication failed. "
            "Check the Azure App Registration credentials, "
            "tenant ID, client ID and client secret. "
            "For local execution, run az login."
        )

    if "Login failed" in text or "18456" in text:

        return (
            "Azure SQL login failed. Verify the Microsoft "
            "Entra identity, database user and permissions."
        )

    if (
        "Cannot open database" in text
        or "4060" in text
    ):

        return (
            "Database unavailable. Check AZURE_SQL_DATABASE "
            "and the SQL server configuration."
        )

    if (
        "No such host" in text
        or "server was not found" in text
        or "getaddrinfo" in text
    ):

        return (
            "Server not found. Check AZURE_SQL_SERVER."
        )

    if "permission was denied" in text:

        return (
            "Permission denied, as the database role "
            f"intends: {text.split('[SQL Server]')[-1].strip()}"
        )

    if (
        "revert" in text.lower()
        or "cookie" in text.lower()
    ):

        return (
            "Refused: typed SQL can't switch back to "
            "the admin's rights. That's the point of the cookie."
        )

    return (
        f"Error: {text.split('[SQL Server]')[-1].strip()}"
    )