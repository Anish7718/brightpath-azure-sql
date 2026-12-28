# BrightPath Enrolment Database — Azure SQL Migration

A practical database migration project that moves the BrightPath Institute enrolment database from SQLite to Azure SQL Database, with Python-based migration, Microsoft Entra ID authentication, T-SQL queries, stored procedures, database roles, and a Streamlit interface.

## Project Overview

This project demonstrates how a local relational database can be migrated to a managed cloud database while maintaining data integrity and implementing database-level security.

The original SQLite database from the M2 project is used as the migration source. The migrated database is hosted on Microsoft Azure SQL Database.

## Architecture

```text
SQLite Database (M2)
        |
        | Python Migration Script
        v
Azure SQL Database
        |
        | Microsoft Entra ID
        v
Python Database Layer
        |
        v
Streamlit Application
        |
        +-- Where is my data?
        +-- Ask in T-SQL
        +-- Stored Procedure
        +-- Roles and Permissions
```

## Technology Stack

- Python 3.12
- Azure SQL Database
- Microsoft Entra ID Authentication
- T-SQL
- Streamlit
- mssql-python
- Azure Identity
- SQLite
- python-dotenv

## Project Structure

```text
brightpath-azure-sql/
│
├── app.py
├── azure_sql.py
├── migrate.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── sql/
│   ├── schema.sql
│   ├── procedures.sql
│   ├── security.sql
│   └── queries.sql
│
├── backups/
│   └── brightpath_backup.db
│
└── docs/
    └── screenshots/
```

## Key Features

### 1. SQLite to Azure SQL Migration
- Migrates five relational tables from SQLite to Azure SQL.
- Uses Python for database connectivity and data transfer.
- Validates source and destination row counts.
- Compares financial totals to verify migration accuracy.

### 2. Azure SQL Database
- Cloud-hosted relational database.
- Microsoft Entra ID authentication.
- Serverless General Purpose configuration.

### 3. T-SQL Queries
- Database metadata inspection.
- Enrolment and payment analysis.
- Fee due and batch reporting.
- SQL Server-specific functions.

### 4. Stored Procedures
- Implements `dbo.usp_enrol_student`.
- Handles student enrolment and payment operations.
- Uses transactions and error handling.
- Enforces database constraints.

### 5. Database Security
- Implements `enrolment_clerk` and `report_reader` roles.
- Demonstrates role-based permissions.
- Uses restricted execution contexts to test database access.

### 6. Streamlit Dashboard
Four interactive sections:
- Where is my data?
- Ask in T-SQL
- Stored procedure
- Roles and permissions

## Migration Verification

Initial migration verification:

| Table | SQLite Rows | Azure SQL Rows |
|---|---:|---:|
| students | 22 | 22 |
| courses | 7 | 7 |
| trainers | 4 | 4 |
| batches | 8 | 8 |
| enrolments | 39 | 39 |
| **Total** | **80** | **80** |

Initial financial validation:

| Metric | SQLite | Azure SQL |
|---|---:|---:|
| Total Paid | ₹346,000 | ₹346,000 |
| Total Fees Due | ₹117,500 | ₹117,500 |

The initial migration passed all row-count and financial-total checks.

Note: Subsequent Streamlit stored-procedure demonstrations inserted two additional enrolment records into Azure SQL. Therefore, the current Azure database may contain more records than the unchanged SQLite source.

## Setup and Installation

### 1. Clone the repository

```powershell
git clone https://github.com/Anish7718/brightpath-azure-sql.git
cd brightpath-azure-sql
```

### 2. Create virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as the reference.

Configure:

```dotenv
AZURE_SQL_SERVER=your-server.database.windows.net
AZURE_SQL_DATABASE=brightpath
SQLITE_PATH=../brightpath-enrolment-db/brightpath.db
AZURE_SQL_CONNECTION_STRING=
```

Do not commit `.env` or database backup files.

### 5. Authenticate with Azure

Install and configure Azure CLI, then authenticate:

```powershell
az login
```

Make sure the authenticated identity has the required Azure SQL permissions and network access.

### 6. Run the application

```powershell
python -m streamlit run app.py
```

## Security Notes

- Microsoft Entra ID is used for database authentication.
- Database access is controlled through SQL roles and permissions.
- Environment variables are used for local configuration.
- Credentials and local database backups are excluded from Git tracking.

## Learning Outcomes

- Migrating relational databases to Azure SQL.
- Working with cloud database connectivity.
- Implementing Microsoft Entra ID authentication.
- Writing T-SQL queries and stored procedures.
- Applying database role-based access control.
- Validating data migration accuracy.
- Building an interactive database application using Streamlit.

## Author

**Anish Kumar**
Netsmartz
MCA — Artificial Intelligence & Machine Learning

GitHub: [Anish7718](https://github.com/Anish7718)