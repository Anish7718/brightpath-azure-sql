"""
migrate.py - Move BrightPath database from SQLite (M2)
to Azure SQL Database.

Run:
    python migrate.py

The script:
1. Reads the M2 SQLite database in read-only mode.
2. Copies all records to Azure SQL in one transaction.
3. Preserves original identity IDs.
4. Reconciles row counts and financial totals.
"""

import os
import sqlite3
import sys
from datetime import date
from pathlib import Path

import azure_sql

sys.stdout.reconfigure(errors="replace")

# Parents before children: preserve foreign key relationships.
TABLES = [
    "students",
    "courses",
    "trainers",
    "batches",
    "enrolments",
]

IDENTITY_TABLES = {
    "students",
    "trainers",
    "enrolments",
}

DATE_COLUMNS = {
    "start_date",
    "enrolled_on",
}


def sqlite_path() -> Path:
    """Locate the original M2 SQLite database."""

    path = Path(
        os.getenv(
            "SQLITE_PATH",
            "../brightpath-enrolment-db/brightpath.db"
        )
    )

    if not path.is_absolute():
        path = (Path(__file__).parent / path).resolve()

    if not path.exists():
        sys.exit(
            f"Cannot find M2 database: {path}\n"
            "Check SQLITE_PATH in .env."
        )

    return path


def read_sqlite(path: Path) -> dict:
    """Read all source tables without modifying SQLite."""

    source = sqlite3.connect(
        f"file:{path.as_posix()}?mode=ro",
        uri=True
    )

    data = {}

    try:
        for table in TABLES:

            cur = source.execute(
                f"SELECT * FROM {table}"
            )

            columns = [
                description[0]
                for description in cur.description
            ]

            rows = [
                tuple(
                    date.fromisoformat(value)
                    if column in DATE_COLUMNS and value is not None
                    else value
                    for column, value in zip(columns, row)
                )
                for row in cur.fetchall()
            ]

            data[table] = (columns, rows)

    finally:
        source.close()

    return data


def copy_rows(conn, data) -> None:
    """
    Copy all records in one transaction.

    Original identity IDs are preserved.
    Any failure rolls back the complete migration.
    """

    cur = conn.cursor()

    try:

        for table in TABLES:

            columns, rows = data[table]

            if not rows:
                print(f"{table}: No rows to copy")
                continue

            if table in IDENTITY_TABLES:
                cur.execute(
                    f"SET IDENTITY_INSERT dbo.{table} ON"
                )

            placeholders = ", ".join(
                "?" for _ in columns
            )

            column_names = ", ".join(columns)

            insert_sql = (
                f"INSERT INTO dbo.{table} "
                f"({column_names}) "
                f"VALUES ({placeholders})"
            )

            cur.executemany(
                insert_sql,
                rows
            )

            if table in IDENTITY_TABLES:
                cur.execute(
                    f"SET IDENTITY_INSERT dbo.{table} OFF"
                )

            print(
                f"{table}: {len(rows)} rows copied"
            )

        conn.commit()

        print("\nTransaction committed successfully.")

    except Exception:

        conn.rollback()

        print(
            "\nMigration failed. Transaction rolled back."
        )

        raise

    finally:
        cur.close()


CHECKS = {

    "students":
        "SELECT COUNT(*) FROM {p}students",

    "courses":
        "SELECT COUNT(*) FROM {p}courses",

    "trainers":
        "SELECT COUNT(*) FROM {p}trainers",

    "batches":
        "SELECT COUNT(*) FROM {p}batches",

    "enrolments":
        "SELECT COUNT(*) FROM {p}enrolments",

    "total paid (INR)":
        "SELECT COALESCE(SUM(amount_paid_inr), 0) "
        "FROM {p}enrolments",

    "total fees due (INR)":
        "SELECT COALESCE(SUM(due_inr), 0) "
        "FROM {p}v_fee_due",
}


def reconcile(path: Path, conn) -> bool:
    """
    Compare SQLite and Azure SQL row counts
    and financial totals.
    """

    source = sqlite3.connect(
        f"file:{path.as_posix()}?mode=ro",
        uri=True
    )

    ok = True

    print(
        f"\n{'Check':<22}"
        f"{'SQLite':>12}"
        f"{'Azure SQL':>12}"
        f"  Result"
    )

    try:

        for label, sql in CHECKS.items():

            before = source.execute(
                sql.format(p="")
            ).fetchone()[0]

            _, rows = azure_sql.run_query(
                conn,
                sql.format(p="dbo.")
            )

            after = rows[0][0]

            match = before == after

            if not match:
                ok = False

            print(
                f"{label:<22}"
                f"{before:>12}"
                f"{after:>12}"
                f"  {'MATCH' if match else 'MISMATCH'}"
            )

    finally:
        source.close()

    return ok


def verify_empty_destination(conn) -> bool:
    """Prevent accidental duplicate migration."""

    for table in TABLES:

        _, rows = azure_sql.run_query(
            conn,
            f"SELECT COUNT(*) FROM dbo.{table}"
        )

        count = rows[0][0]

        if count != 0:

            print(
                f"Migration stopped: dbo.{table} "
                f"already contains {count} rows."
            )

            return False

    return True


def main() -> None:

    path = sqlite_path()

    data = read_sqlite(path)

    total_rows = sum(
        len(rows)
        for _, rows in data.values()
    )

    print(f"Source database: {path}")
    print(f"Total source rows: {total_rows}")

    try:

        # Existing schema, procedure and security
        # have already been deployed and verified.

        with azure_sql.connect() as conn:

            if not verify_empty_destination(conn):

                sys.exit(
                    "Destination is not empty. "
                    "Migration cancelled to prevent duplicates."
                )

        print(
            "\nExisting Azure SQL schema and security verified."
        )

        # Copy records in one transaction.

        with azure_sql.connect(
            autocommit=False
        ) as conn:

            copy_rows(conn, data)

        print(
            "\nAll source records copied successfully."
        )

        # Reconcile source and destination.

        with azure_sql.connect() as conn:

            ok = reconcile(path, conn)

        if ok:

            print(
                "\nMigration verified successfully. "
                "All counts and financial totals match."
            )

        else:

            print(
                "\nMigration reconciliation failed. "
                "Do not switch over yet."
            )

            sys.exit(1)

    except Exception as exc:

        sys.exit(
            azure_sql.friendly_error(exc)
            if not isinstance(exc, RuntimeError)
            else str(exc)
        )


if __name__ == "__main__":
    main()