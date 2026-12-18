-- 5c: filial üzrə aylıq gəlir artımı faizi (LAG)
WITH monthly AS (
    SELECT b.branch_name,
           d.year,
           d.month,
           SUM(f.revenue) AS revenue
    FROM fact_enrollment AS f
    INNER JOIN dim_branch AS b ON f.branch_key = b.branch_key
    INNER JOIN dim_date AS d ON f.date_key = d.date_key
    GROUP BY b.branch_name, d.year, d.month
),
with_prev AS (
    SELECT branch_name, year, month, revenue,
           LAG(revenue) OVER (PARTITION BY branch_name ORDER BY year, month) AS prev_revenue
    FROM monthly
)
SELECT branch_name, year, month, revenue, prev_revenue,
       ROUND((revenue - prev_revenue) * 100.0 / prev_revenue, 2) AS growth_pct
FROM with_prev
ORDER BY branch_name, year, month;
