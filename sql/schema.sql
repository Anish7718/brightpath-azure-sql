-- schema.sql - BrightPath's enrolment database in T-SQL (Azure SQL Database)
-- The SAME design as M2's sql/schema.sql.

-- Students
CREATE TABLE dbo.students (
    student_id INT IDENTITY(1,1) NOT NULL
        CONSTRAINT pk_students PRIMARY KEY,
    full_name NVARCHAR(100) NOT NULL,
    email NVARCHAR(254) NOT NULL
        CONSTRAINT uq_students_email UNIQUE,
    city NVARCHAR(60) NULL
);

-- Courses
CREATE TABLE dbo.courses (
    course_code VARCHAR(10) NOT NULL
        CONSTRAINT pk_courses PRIMARY KEY,
    course_name NVARCHAR(100) NOT NULL,
    duration_weeks TINYINT NOT NULL
        CONSTRAINT ck_courses_weeks CHECK (duration_weeks > 0),
    fee_inr INT NOT NULL
        CONSTRAINT ck_courses_fee CHECK (fee_inr >= 0)
);

-- Trainers
CREATE TABLE dbo.trainers (
    trainer_id INT IDENTITY(1,1) NOT NULL
        CONSTRAINT pk_trainers PRIMARY KEY,
    full_name NVARCHAR(100) NOT NULL
        CONSTRAINT uq_trainers_name UNIQUE
);

-- Batches
CREATE TABLE dbo.batches (
    batch_code VARCHAR(20) NOT NULL
        CONSTRAINT pk_batches PRIMARY KEY,
    course_code VARCHAR(10) NOT NULL
        CONSTRAINT fk_batches_courses REFERENCES dbo.courses (course_code),
    trainer_id INT NOT NULL
        CONSTRAINT fk_batches_trainers REFERENCES dbo.trainers (trainer_id),
    start_date DATE NOT NULL,
    mode VARCHAR(10) NOT NULL
        CONSTRAINT ck_batches_mode CHECK (mode IN ('Online', 'Classroom', 'Hybrid'))
);

-- Enrolments
CREATE TABLE dbo.enrolments (
    enrolment_id INT IDENTITY(1,1) NOT NULL
        CONSTRAINT pk_enrolments PRIMARY KEY,
    student_id INT NOT NULL
        CONSTRAINT fk_enrolments_students REFERENCES dbo.students (student_id),
    batch_code VARCHAR(20) NOT NULL
        CONSTRAINT fk_enrolments_batches REFERENCES dbo.batches (batch_code),
    enrolled_on DATE NOT NULL,
    amount_paid_inr INT NOT NULL
        CONSTRAINT df_enrolments_paid DEFAULT 0
        CONSTRAINT ck_enrolments_paid CHECK (amount_paid_inr >= 0),
    status VARCHAR(10) NOT NULL
        CONSTRAINT df_enrolments_status DEFAULT 'Active'
        CONSTRAINT ck_enrolments_status CHECK (status IN ('Active', 'Completed', 'Dropped')),
    CONSTRAINT uq_enrolments_student_batch UNIQUE (student_id, batch_code)
);

-- Indexes
CREATE INDEX ix_enrolments_batch
    ON dbo.enrolments (batch_code);

CREATE INDEX ix_batches_course
    ON dbo.batches (course_code);
GO

-- View: Batch occupancy
CREATE VIEW dbo.v_batch_fill AS
SELECT
    b.batch_code,
    c.course_name,
    b.start_date,
    b.mode,
    t.full_name AS trainer,
    COUNT(e.enrolment_id) AS students
FROM dbo.batches b
JOIN dbo.courses c
    ON c.course_code = b.course_code
JOIN dbo.trainers t
    ON t.trainer_id = b.trainer_id
LEFT JOIN dbo.enrolments e
    ON e.batch_code = b.batch_code
    AND e.status <> 'Dropped'
GROUP BY
    b.batch_code,
    c.course_name,
    b.start_date,
    b.mode,
    t.full_name;
GO

-- View: Outstanding fees
CREATE VIEW dbo.v_fee_due AS
SELECT
    s.full_name,
    s.email,
    e.batch_code,
    c.fee_inr,
    e.amount_paid_inr,
    c.fee_inr - e.amount_paid_inr AS due_inr
FROM dbo.enrolments e
JOIN dbo.students s
    ON s.student_id = e.student_id
JOIN dbo.batches b
    ON b.batch_code = e.batch_code
JOIN dbo.courses c
    ON c.course_code = b.course_code
WHERE e.status = 'Active'
    AND e.amount_paid_inr < c.fee_inr;
GO