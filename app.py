"""
app.py - BrightPath Enrolment Database
Public demonstration mode after Azure infrastructure decommissioning.

Run locally:
streamlit run app.py
"""

import streamlit as st

st.set_page_config(
    page_title="BrightPath | Azure SQL Project",
    page_icon="☁️",
    layout="wide"
)

# ---------------------------------------------------------
# Project configuration
# ---------------------------------------------------------

GITHUB_URL = "https://github.com/Anish7718/brightpath-azure-sql"

ARCHIVED_NOTICE = """
This project was successfully developed, tested and deployed
using Microsoft Azure SQL Database.

To avoid ongoing cloud infrastructure costs, the original
Azure SQL Server and database have been decommissioned.

The application interface and source code remain available
for demonstration and educational purposes.

To run the complete application, configure your own Azure SQL
Database, credentials and environment variables using the
instructions provided in the GitHub repository.
"""


def maintenance_notice():
    st.warning(
        "Backend services are currently unavailable. "
        "The original Azure SQL infrastructure has been decommissioned."
    )

    st.info(
        "To use this functionality, connect your own Azure SQL "
        "Database and configure the project credentials."
    )

    st.link_button(
        "📘 View Setup Instructions on GitHub",
        GITHUB_URL
    )


# ---------------------------------------------------------
# Header
# ---------------------------------------------------------

st.title("☁️ BrightPath Enrolment Database")
st.caption(
    "M3 Project | SQLite to Microsoft Azure SQL Database Migration"
)

st.success("✅ Project Development and Deployment Successfully Completed")

# ---------------------------------------------------------
# Archived project notice
# ---------------------------------------------------------

with st.container(border=True):

    st.subheader("📦 Project Archived – Backend Decommissioned")

    st.write(ARCHIVED_NOTICE)

    col1, col2 = st.columns(2)

    with col1:
        st.link_button(
            "💻 Explore GitHub Repository",
            GITHUB_URL,
            type="primary",
            use_container_width=True
        )

    with col2:
        st.button(
            "🔒 Backend Status: Decommissioned",
            disabled=True,
            use_container_width=True
        )

# ---------------------------------------------------------
# Project information
# ---------------------------------------------------------

st.subheader("Project Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Source Database", "SQLite")
col2.metric("Target Database", "Azure SQL")
col3.metric("Initial Migrated Records", "80")

st.markdown("---")

# ---------------------------------------------------------
# Original four project sections
# ---------------------------------------------------------

tab_where, tab_sql, tab_proc, tab_roles = st.tabs(
    [
        "1 · Where is my data?",
        "2 · Ask in T-SQL",
        "3 · Stored procedure",
        "4 · Roles and permissions"
    ]
)

# ---------------------------------------------------------
# Tab 1
# ---------------------------------------------------------

with tab_where:

    st.subheader("Database Overview")

    st.write(
        "Originally, this section connected to Azure SQL Database "
        "and displayed database information, table records and "
        "database service configuration."
    )

    st.markdown("""
    **Original database tables:**

    - students
    - courses
    - trainers
    - batches
    - enrolments
    """)

    if st.button("🔌 Connect and look around", type="primary"):
        maintenance_notice()


# ---------------------------------------------------------
# Tab 2
# ---------------------------------------------------------

with tab_sql:

    st.subheader("T-SQL Query Explorer")

    st.write(
        "The original application provided predefined T-SQL queries "
        "for database exploration, reporting and analysis."
    )

    st.code(
        """
SELECT
    course_code,
    course_name,
    fee_inr
FROM dbo.courses;
        """,
        language="sql"
    )

    st.caption(
        "Original implementation supported named queries and "
        "read-only execution using the demo_reader database user."
    )

    if st.button("▶ Run T-SQL Query", type="primary"):
        maintenance_notice()


# ---------------------------------------------------------
# Tab 3
# ---------------------------------------------------------

with tab_proc:

    st.subheader("Student Enrolment Workflow")

    st.write(
        "The original application used the stored procedure "
        "dbo.usp_enrol_student to process student enrolments "
        "and payments."
    )

    col1, col2, col3 = st.columns(3)

    col1.text_input(
        "Student email",
        placeholder="student@example.com"
    )

    col2.text_input(
        "Batch code",
        placeholder="DA-201-MAR"
    )

    col3.number_input(
        "Amount paid (₹)",
        min_value=0,
        value=18000,
        step=500
    )

    st.caption(
        "The original stored procedure implemented transaction "
        "handling and database integrity checks."
    )

    if st.button("📝 Enrol Student", type="primary"):
        maintenance_notice()


# ---------------------------------------------------------
# Tab 4
# ---------------------------------------------------------

with tab_roles:

    st.subheader("Database Roles and Permissions")

    st.write(
        "The original implementation demonstrated SQL Server "
        "role-based access control."
    )

    with st.container(border=True):

        st.markdown("**demo_reader**")

        st.write(
            "Read-only access through the report_reader role."
        )

    with st.container(border=True):

        st.markdown("**demo_clerk**")

        st.write(
            "Restricted table access with permission to execute "
            "the authorised enrolment stored procedure."
        )

    if st.button("🔐 Test Database Permissions", type="primary"):
        maintenance_notice()


# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:gray;">

    <b>BrightPath Enrolment Database – M3 Project</b><br>

    Built using Python · T-SQL · Azure SQL · Microsoft Entra ID · Streamlit

    <br><br>

    Backend infrastructure decommissioned to avoid ongoing
    cloud infrastructure costs.

    <br><br>

    © 2026 BrightPath Project | Educational Demonstration

    </div>
    """,
    unsafe_allow_html=True
)