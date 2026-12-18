-- 5d: heç vaxt qeydiyyat olmayan kurslar (anti-join)
SELECT c.course_key, c.course_id, c.title, c.category, c.price
FROM dim_course AS c
LEFT JOIN fact_enrollment AS f ON c.course_key = f.course_key
WHERE f.enrollment_id IS NULL
ORDER BY c.course_id;
