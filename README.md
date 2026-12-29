# BrightPath Enrolment Database — Azure SQL Migration

A practical database migration project demonstrating the migration of a relational database from SQLite to Microsoft Azure SQL Database, with Python-based migration, Microsoft Entra ID authentication, T-SQL queries, stored procedures, database roles, and a Streamlit dashboard.

**Project Status: Successfully Completed | Backend Infrastructure Decommissioned**

## Project Overview

This project demonstrates how a local relational database can be migrated to a managed cloud database while maintaining data integrity and implementing database-level security.

The original SQLite database from the M2 project was used as the migration source. The database was successfully migrated to Microsoft Azure SQL Database, integrated with a Python application, and deployed using Streamlit Community Cloud.

After successful development, testing, and deployment, the original Azure SQL infrastructure was decommissioned to avoid ongoing cloud infrastructure costs.

The GitHub repository and Streamlit interface remain publicly available for demonstration and educational purposes.

## Current Deployment Status

| Component | Status |
|---|---|
| GitHub Source Code | Available |
| Streamlit Interface | Available |
| Original Azure SQL Database | Decommissioned |
| Original Azure SQL Server | Decommissioned |
| Backend Database Connectivity | Inactive |
| Local Setup with Own Azure Resources | Supported |

**Important:** The live application currently operates in demonstration mode. Database-dependent functionality requires users to configure their own Azure SQL infrastructure and credentials.

## Architecture

### Original Architecture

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

### Current Demonstration Architecture

```text
GitHub Repository
        |
        v
Streamlit Community Cloud
        |
        v
Public Demonstration Interface
        |
        +-- Project Overview
        +-- Database Architecture
        +-- T-SQL Demonstration
        +-- Stored Procedure Overview
        +-- Security Demonstration

Original Azure SQL Infrastructure:
DECOMMISSIONED
```

## Technology Stack

- Python 3.12
- Microsoft Azure SQL Database
- Microsoft Entra ID Authentication
- T-SQL
- Streamlit
- mssql-python
- Azure Identity
- SQLite
- python-dotenv
- Git and GitHub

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
├── README.md
│
├── sql/
│   ├── schema.sql
│   ├── procedures.sql
│   ├── security.sql
│   └── queries.sql
│
└── docs/
    └── screenshots/
```

## Key Features

### 1. SQLite to Azure SQL Migration

- Migrated five relational tables from SQLite to Azure SQL.
- Used Python for database connectivity and data transfer.
- Validated source and destination row counts.
- Compared financial totals to verify migration accuracy.

### 2. Azure SQL Database

- Cloud-hosted relational database.
- Microsoft Entra ID authentication.
- General Purpose Serverless configuration.
- Database connectivity and cloud resource management.

### 3. T-SQL Queries

- Database metadata inspection.
- Enrolment and payment analysis.
- Fee due and batch reporting.
- SQL Server-specific functions.

### 4. Stored Procedures

- Implemented `dbo.usp_enrol_student`.
- Handled student enrolment and payment operations.
- Used transactions and error handling.
- Enforced database constraints.

### 5. Database Security

- Implemented `enrolment_clerk` and `report_reader` roles.
- Demonstrated role-based permissions.
- Used restricted execution contexts to test database access.

### 6. Streamlit Dashboard

Four interactive sections:

- Where is my data?
- Ask in T-SQL
- Stored procedure
- Roles and permissions

The current public interface preserves these sections as a demonstration of the original implementation.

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

Subsequent Streamlit stored-procedure demonstrations inserted two additional enrolment records into Azure SQL. The original M2 SQLite database remained unchanged.

## Running the Public Demonstration Interface

Clone the repository:

```powershell
git clone https://github.com/Anish7718/brightpath-azure-sql.git
cd brightpath-azure-sql
```

Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the application:

```powershell
python -m streamlit run app.py
```

The application opens in demonstration mode without requiring the original Azure SQL infrastructure.

## Running with Your Own Azure SQL Database

To reactivate the original backend functionality:

1. Create your own Azure SQL logical server and database.
2. Execute the provided SQL scripts in the appropriate order.
3. Configure Microsoft Entra ID authentication.
4. Configure the required database users and permissions.
5. Set up the required environment variables and credentials.
6. Configure Azure SQL firewall access for your application environment.
7. Run the migration script if you have access to the original SQLite source database.
8. Restore the original backend-enabled application implementation before testing database operations.

Refer to `.env.example`, `azure_sql.py`, `migrate.py`, and the SQL scripts for the configuration and implementation details.

**Note:** The original Azure resources and credentials are not provided. Users must supply their own Azure subscription, database, identity configuration, and network access.

## Security Notes

- Microsoft Entra ID was used for database authentication.
- Database access was controlled through SQL roles and permissions.
- Environment variables were used for local configuration.
- Credentials and local database backups were excluded from Git tracking.
- No original Azure credentials or client secrets are provided in this repository.

## Learning Outcomes

- Migrating relational databases to Azure SQL.
- Working with cloud database connectivity.
- Implementing Microsoft Entra ID authentication.
- Writing T-SQL queries and stored procedures.
- Applying database role-based access control.
- Validating data migration accuracy.
- Building an interactive database application using Streamlit.
- Managing cloud deployment and infrastructure costs.

## Author

**Anish Kumar**  
Netsmartz  
MCA — Artificial Intelligence & Machine Learning

GitHub: https://github.com/Anish7718

---

**Project Development and Deployment Successfully Completed.**

The original backend infrastructure was decommissioned after successful testing to avoid ongoing cloud costs. The source code remains available for learning, demonstration, and independent deployment.