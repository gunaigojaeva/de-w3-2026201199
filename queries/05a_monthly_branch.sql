-- 5a: filial üzrə aylıq qeydiyyat sayı və gəlir (CTE ilə)
WITH monthly AS (
    SELECT b.branch_name,
           d.year,
           d.month,
           COUNT(*) AS enrollment_cnt,
           SUM(f.revenue) AS revenue
    FROM fact_enrollment AS f
    INNER JOIN dim_branch AS b ON f.branch_key = b.branch_key
    INNER JOIN dim_date AS d ON f.date_key = d.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT branch_name, year, month, enrollment_cnt, revenue
FROM monthly
ORDER BY branch_name, year, month;
