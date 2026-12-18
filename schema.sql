-- Ulduz sxemi: onlayn_kurs domeni (ID 2026201199)
-- Dənəvərlik: 1 sətir = bir tələbənin bir gündə, bir filialda bir kursa qeydiyyatı

CREATE TABLE dim_date (
    date_key    INTEGER  PRIMARY KEY,          -- YYYYMMDD
    full_date   DATE     NOT NULL UNIQUE,
    year        SMALLINT NOT NULL,
    quarter     SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month       SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  VARCHAR  NOT NULL,
    day         SMALLINT NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week SMALLINT NOT NULL CHECK (day_of_week BETWEEN 1 AND 7)
);

CREATE TABLE dim_branch (
    branch_key  INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_course (
    course_key INTEGER      PRIMARY KEY,
    course_id  INTEGER      NOT NULL UNIQUE,
    title      VARCHAR      NOT NULL,
    category   VARCHAR      NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price      DECIMAL(8,2) NOT NULL CHECK (price > 0)
);

-- SCD tip 2: hər dəyişiklik yeni sətir. Cari versiya: valid_to = 9999-12-31
CREATE TABLE dim_student (
    student_key INTEGER PRIMARY KEY,
    student_id  INTEGER NOT NULL,
    name        VARCHAR NOT NULL,
    branch      VARCHAR NOT NULL,
    plan        VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from  DATE    NOT NULL,
    valid_to    DATE    NOT NULL DEFAULT DATE '9999-12-31',
    is_current  BOOLEAN NOT NULL,
    UNIQUE (student_id, valid_from),
    CHECK (valid_to > valid_from)
);

CREATE TABLE fact_enrollment (
    enrollment_id INTEGER      PRIMARY KEY,
    student_key   INTEGER      NOT NULL REFERENCES dim_student (student_key),
    course_key    INTEGER      NOT NULL REFERENCES dim_course (course_key),
    date_key      INTEGER      NOT NULL REFERENCES dim_date (date_key),
    branch_key    INTEGER      NOT NULL REFERENCES dim_branch (branch_key),
    quantity      SMALLINT     NOT NULL CHECK (quantity BETWEEN 1 AND 4),
    revenue       DECIMAL(10,2) NOT NULL CHECK (revenue > 0)
);
