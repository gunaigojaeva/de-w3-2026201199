-- Tapşırıq 4: ən çox versiyası olan tələbənin bütün versiyaları
WITH most_changed AS (
    SELECT student_id
    FROM dim_student
    GROUP BY student_id
    ORDER BY COUNT(*) DESC, student_id
    LIMIT 1
)
SELECT s.student_key, s.student_id, s.name, s.branch, s.plan,
       s.valid_from, s.valid_to, s.is_current
FROM dim_student AS s
INNER JOIN most_changed AS m ON s.student_id = m.student_id
ORDER BY s.valid_from;
