-- 5b: hər ayın top-3 kursu (gəlirə görə), RANK ilə
WITH course_month AS (
    SELECT d.year,
           d.month,
           c.title,
           SUM(f.revenue) AS revenue
    FROM fact_enrollment AS f
    INNER JOIN dim_course AS c ON f.course_key = c.course_key
    INNER JOIN dim_date AS d ON f.date_key = d.date_key
    GROUP BY d.year, d.month, c.title
),
ranked AS (
    SELECT year, month, title, revenue,
           RANK() OVER (PARTITION BY year, month ORDER BY revenue DESC) AS rnk
    FROM course_month
)
SELECT year, month, rnk, title, revenue
FROM ranked
WHERE rnk <= 3
ORDER BY year, month, rnk;
