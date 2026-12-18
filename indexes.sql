-- 5f: indekslər (ən yavaş sorğu üçün)
CREATE INDEX idx_fact_course ON fact_enrollment (course_key);
CREATE INDEX idx_fact_date ON fact_enrollment (date_key);
