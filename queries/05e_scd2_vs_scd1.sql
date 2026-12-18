-- 5e: filial üzrə gəlir: SCD 2 (hadisə anındakı filial) vs SCD 1 (cari filial)
WITH scd2 AS (
    SELECT s.branch, SUM(f.revenue) AS revenue
    FROM fact_enrollment AS f
    INNER JOIN dim_student AS s ON f.student_key = s.student_key
    GROUP BY s.branch
),
scd1 AS (
    SELECT cur.branch, SUM(f.revenue) AS revenue
    FROM fact_enrollment AS f
    INNER JOIN dim_student AS s ON f.student_key = s.student_key
    INNER JOIN dim_student AS cur
        ON s.student_id = cur.student_id AND cur.is_current
    GROUP BY cur.branch
)
SELECT a.branch,
       a.revenue AS scd2_revenue,
       b.revenue AS scd1_revenue,
       b.revenue - a.revenue AS diff
FROM scd2 AS a
INNER JOIN scd1 AS b ON a.branch = b.branch
ORDER BY a.branch;
